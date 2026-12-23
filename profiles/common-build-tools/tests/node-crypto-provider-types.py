#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Compile Node 26.15.1 crypto expressions against OpenSSL and BoringSSL."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode = True

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--node-source', type=Path, required=True,
                    help='Node 26.15.1 source after the complete recipe patch series')
parser.add_argument('--host-prefix', type=Path, required=True,
                    help='selected host tool prefix')
parser.add_argument('--cxx', type=Path, required=True,
                    help='selected target C++ compiler binding')
parser.add_argument('--openssl-include', type=Path, required=True,
                    help='selected target OpenSSL include root')
parser.add_argument('--boringssl-include', type=Path, required=True,
                    help='Electron BoringSSL include root')
parser.add_argument('--work', type=Path, required=True,
                    help='new diagnostics directory')
a = parser.parse_args()
node_source = a.node_source.resolve(strict=True)
host_prefix = a.host_prefix.resolve(strict=True)
cxx = a.cxx.resolve(strict=True)
openssl = a.openssl_include.resolve(strict=True)
boringssl = a.boringssl_include.resolve(strict=True)
work = a.work.resolve()
if work.exists():
    parser.error('--work must be a new directory')
version_header = node_source / 'src/node_version.h'
if not version_header.is_file():
    parser.error('--node-source is not a Node source tree')
version_text = version_header.read_text()
def version_macro(part):
    match = re.search(rf'^#define NODE_{part}_VERSION (\d+)$', version_text,
                      re.MULTILINE)
    return match.group(1) if match else None


version = tuple(version_macro(part) for part in ('MAJOR', 'MINOR', 'PATCH'))
if version != ('26', '15', '1'):
    parser.error(f'--node-source must be Node 26.15.1, got {version!r}')
source_files = ('crypto_common.cc', 'crypto_context.cc', 'crypto_hash.cc',
                'crypto_x509.cc', 'crypto_x509.h')
if any(not (node_source / 'src/crypto' / name).is_file() for name in source_files):
    parser.error('--node-source lacks the production crypto files')
if not os.access(cxx, os.X_OK):
    parser.error('--cxx must name an executable compiler')
if not (host_prefix / 'bin').is_dir():
    parser.error('--host-prefix must contain the selected bin directory')
if not openssl.is_dir() or not boringssl.is_dir():
    parser.error('both provider include roots must exist')
work.mkdir(parents=True)


def for_header(text, selector):
    """Return the complete production for-header containing selector."""
    position = 0
    matches = []
    while True:
        start = text.find('for (', position)
        if start < 0:
            break
        opening = start + len('for ')
        depth = 0
        end = None
        for index in range(opening, len(text)):
            if text[index] == '(':
                depth += 1
            elif text[index] == ')':
                depth -= 1
                if depth == 0:
                    end = index + 1
                    break
        if end is None:
            raise ValueError('unterminated production for-header')
        header = text[start:end]
        if selector in header:
            after = end
            while after < len(text) and text[after].isspace():
                after += 1
            if after >= len(text) or text[after] != '{':
                raise ValueError('selected production loop has no block')
            matches.append(header)
        position = end
    if len(matches) != 1:
        raise ValueError(f'expected one production loop for {selector}, got {len(matches)}')
    return ' '.join(matches[0].split())


def issuer_index_declaration(text):
    start = text.index('MaybeLocal<Object> AddIssuerChainToObject(')
    loop = text.index('for (i = 0; i < sk_X509_num(peer_certs.get()); i++) {', start)
    declarations = [line.strip() for line in text[start:loop].splitlines()
                    if re.fullmatch(r'\s*(?:int|size_t|OPENSSL_SIZE_T|decltype\(.+\))\s+i;\s*', line)]
    if not declarations:
        raise ValueError('missing AddIssuerChainToObject index declaration')
    return declarations[-1]


def function_last_parameter(text, marker):
    start = text.index(marker) + len(marker)
    opening = text.index('(', start - 1)
    depth = 0
    for index in range(opening, len(text)):
        if text[index] == '(':
            depth += 1
        elif text[index] == ')':
            depth -= 1
            if depth == 0:
                parameter = ' '.join(text[opening + 1:index].split(',')[-1].split())
                return parameter.split('=', 1)[0].strip()
    raise ValueError('unterminated X509CertificateSnapshot::Create signature')


def expressions(root):
    common = (root / 'src/crypto/crypto_common.cc').read_text()
    context = (root / 'src/crypto/crypto_context.cc').read_text()
    hash_source = (root / 'src/crypto/crypto_hash.cc').read_text()
    x509_cc = (root / 'src/crypto/crypto_x509.cc').read_text()
    x509_h = (root / 'src/crypto/crypto_x509.h').read_text()
    ncrypto_h = (root / 'deps/ncrypto/ncrypto.h').read_text()
    alias = re.search(
        r'#ifdef OPENSSL_IS_BORINGSSL\s+(?://[^\n]*\n\s*)*'
        r'using OPENSSL_SIZE_T = size_t;\s+#else\s+'
        r'using OPENSSL_SIZE_T = int;\s+#endif',
        ncrypto_h,
    )
    if alias is None:
        raise ValueError('missing production OPENSSL_SIZE_T provider alias')
    loops = [
        (common, 'sk_X509_num(ssl_certs)', None, 'ssl_certs'),
        (common, 'sk_X509_num(peer_certs.get())', issuer_index_declaration(common),
         'peer_certs.get()'),
        (context, 'sk_X509_num(extra_certs)', None, 'extra_certs'),
        (context, 'sk_X509_num(certs)', None, 'certs'),
        (context, 'sk_X509_num(extra_certs.get())', None, 'extra_certs.get()'),
    ]
    output = ['''#include <openssl/evp.h>
#include <openssl/stack.h>
#include <openssl/x509.h>
#include <cstddef>

''']
    output.append(alias.group(0) + '\n\n')
    output.append('''struct TestStack {
  const STACK_OF(X509)* get() const { return nullptr; }
  operator const STACK_OF(X509)*() const { return nullptr; }
};
''')
    for number, (text, selector, declaration, stack_expr) in enumerate(loops):
        header = for_header(text, selector)
        name = {'ssl_certs': 'ssl_certs', 'peer_certs.get()': 'peer_certs',
                'extra_certs': 'extra_certs', 'certs': 'certs',
                'extra_certs.get()': 'extra_certs'}[stack_expr]
        init = (f'const STACK_OF(X509)* {name} = nullptr;'
                if name in ('ssl_certs', 'certs') else f'TestStack {name};')
        output.append(f'void loop_{number}() {{\n  {init}\n')
        if declaration:
            output.append('  ' + declaration + '\n')
        output.append('  ' + header + ' {\n')
        output.append(f'    (void)sk_X509_value({stack_expr}, i);\n  }}\n}}\n')
    source_param = function_last_parameter(x509_cc, 'X509CertificateSnapshot::Create')
    header_param = function_last_parameter(
        x509_h, 'static std::shared_ptr<const X509CertificateSnapshot> Create')
    if source_param != header_param:
        raise ValueError('X509CertificateSnapshot::Create declaration and definition differ')
    parameter_name = source_param.split()[-1]
    if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', parameter_name):
        raise ValueError('unsupported issuer start parameter name')
    output.append(f'''struct TestCertificate {{
  static void new_with_issuers(const STACK_OF(X509)* issuer_chain, {header_param});
}};
void TestCertificate::new_with_issuers(
    const STACK_OF(X509)* issuer_chain, {source_param}) {{
  if (issuer_chain != nullptr && {parameter_name} < sk_X509_num(issuer_chain)) {{
    (void)sk_X509_value(issuer_chain, {parameter_name});
  }}
}}
''')
    declaration = next((line.strip() for line in hash_source.splitlines()
                        if 'output_length = EVP_MD_size(md);' in line), None)
    comparison = next((line.strip() for line in hash_source.splitlines()
                       if 'if (output_length != EVP_MD_size(md)) {' in line), None)
    if declaration is None or comparison is None:
        raise ValueError('missing production digest-size declaration/comparison')
    output.append(f'''void check_hash_length(const EVP_MD* md) {{
  {declaration}
  {comparison}
    return;
  }}
}}
''')
    return ''.join(output)


fixture = work / 'provider-expressions.cc'
fixture.write_text(expressions(node_source))
env = dict(os.environ)
env['PATH'] = str(host_prefix / 'bin')
for provider, include in (('OpenSSL', openssl), ('BoringSSL', boringssl)):
    command = [str(cxx), '-std=c++23', '-Werror=sign-compare', '-fsyntax-only',
               '-isystem', str(include), str(fixture)]
    result = subprocess.run(command, cwd=work, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True)
    if result.returncode:
        raise SystemExit(f'{provider} compile failed:\n{result.stderr}')
    print(f'{provider}: PASS')
print('Node 26.15.1 production crypto expressions compile with both providers.')
