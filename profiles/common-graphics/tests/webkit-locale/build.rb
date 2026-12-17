#!/usr/bin/env ruby
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Selected actual Skia translation units.
require_relative '../webkit-archive'
require 'fileutils'
require 'json'
require 'open3'
require 'shellwords'
abort 'Usage: build.rb WEBKIT_ARCHIVE TARGET_CXX SYSROOT NEW_OUTPUT' unless ARGV.size == 4
archive, target_cxx, sysroot, output = ARGV.map { |path| File.expand_path(path) }
abort 'Output must be new.' if File.exist?(output) || File.symlink?(output)
distname = webkit_source(archive)
root = File.expand_path('../../../..', __dir__)
native = Shellwords.split(ENV.fetch('NATIVE_CXX'))
abort 'NATIVE_CXX must name a genuine compiler.' if native.empty?
Dir.mkdir(output)
commands = []
run = lambda do |name, argv, input: '', environment: {}|
  stdout, stderr, status = Open3.capture3(environment, *argv, stdin_data: input)
  File.write(output + '/' + name + '.log', stdout + stderr)
  commands << {name: name, argv: argv, environment: environment, exit: status.exitstatus}
  File.write(output + '/commands.json', JSON.pretty_generate(commands) + "\n")
  raise name unless status.success?
  stdout
end
machine = run.call('target', [target_cxx, '-dumpmachine']).strip
raise 'The target must be AArch64.' unless machine.match?(/\Aaarch64-(unknown)?-netbsd/)
{'target' => [target_cxx], 'native' => native}.each do |mode, compiler|
  raise "Use SDK Clang for #{mode}." unless run.call(mode + '-version', compiler + ['--version']).include?('clang version 23.')
end
run.call('extract-skia', ['tar', '-xJf', archive, '-C', output, distname + '/Source/ThirdParty/skia'])
source = output + '/' + distname
patches = Dir[root + '/pkgsrc/www/webkit-gtk41/patches/patch-Source_ThirdParty_skia*'].sort
raise 'Expected the complete three-patch Skia set.' unless patches.size == 3
patches.each { |path| run.call(File.basename(path), ['patch', '-f', '-p0', '-F', '0', '-d', source], input: File.read(path)) }
source += '/Source/ThirdParty/skia'
units = %w[src/core/SkString.cpp src/core/SkUTF.cpp src/core/SkContainers.cpp src/core/SkDebug.cpp src/core/SkLog.cpp src/ports/SkLog_stdio.cpp src/ports/SkMemory_malloc.cpp src/sksl/SkSLString.cpp src/utils/SkParse.cpp src/utils/SkLogHandler.cpp]
extra = %w[src/sksl/SkSLOutputStream.cpp src/sksl/tracing/SkSLDebugTracePriv.cpp src/utils/SkJSONWriter.cpp]
flags = ['-std=c++23', '-O2', '-g', '-DSK_DEBUG', '-ffunction-sections', '-fdata-sections', '-I' + source, '-pthread']
target = [target_cxx, '--sysroot=' + sysroot]
darwin = RUBY_PLATFORM.include?('darwin')
native += %w[-fsanitize=address -fno-omit-frame-pointer] if darwin
target_environment = %w[LIBRARY_PATH CPATH C_INCLUDE_PATH CPLUS_INCLUDE_PATH].to_h { |name| [name, nil] }
%w[native target].each do |mode|
  directory = output + '/' + mode
  Dir.mkdir(directory)
  compiler = mode == 'native' ? native : target
  environment = mode == 'native' ? {} : target_environment
  objects = []
  (units + extra).each_with_index do |unit, index|
    object = directory + '/' + index.to_s + '.o'
    run.call(mode + '-' + index.to_s, compiler + flags + ['-c', source + '/' + unit, '-o', object], environment: environment)
    objects << object if index < units.size
  end
  link = mode == 'native' && darwin ? '-Wl,-dead_strip' : '-Wl,--gc-sections'
  dependencies = mode == 'target' ? ['-MD', '-MF', directory + '/contract.d'] : []
  run.call(mode + '-link', compiler + flags + dependencies + [__dir__ + '/contract.cpp', *objects, link, '-o', directory + '/contract'], environment: environment)
end
# Keep system-header dependencies: -MMD would hide the selected C++ locale header.
dependency_file = output + '/target/contract.d'
selected_headers = Shellwords.split(File.read(dependency_file).gsub(/\\\n/, ' ')).select do |path|
  path.end_with?('/__locale')
end
expected_header = sysroot + '/usr/include/c++/__locale'
raise 'The target compiler did not use the supplied SDK C++ locale header.' unless
  selected_headers.size == 1 && File.realpath(selected_headers.first) == File.realpath(expected_header)
locale = ENV.fetch('COMMA_LOCALE', 'fr_FR.UTF-8')
if darwin
  run.call('native-asan', [output + '/native/contract', locale],
           environment: {'ASAN_OPTIONS' => 'detect_leaks=1:halt_on_error=1'})
else
  run.call('native-run', [output + '/native/contract', locale])
  run.call('native-memcheck', Shellwords.split(ENV.fetch('MEMCHECK', 'valgrind')) +
           ['--leak-check=full', '--show-leak-kinds=all', '--errors-for-leak-kinds=all', '--error-exitcode=99', output + '/native/contract', locale])
end
inputs = [__FILE__, __dir__ + '/contract.cpp', archive, target_cxx, expected_header,
          sysroot + '/usr/lib/libc++.so.1'] + patches
File.write(output + '/result.json', JSON.pretty_generate({
  scope: 'Run native Skia APIs with a memory check. Build all adapted units for the host and target.',
  memory_check: darwin ? 'AddressSanitizer' : 'Memcheck',
  target_locale_header: {path: selected_headers.first, realpath: File.realpath(selected_headers.first),
                         dependencies_sha256: Digest::SHA256.file(dependency_file).hexdigest},
  inputs: inputs.to_h { |path| [path, Digest::SHA256.file(path).hexdigest] },
  binaries: %w[native target].to_h { |mode| [mode, Digest::SHA256.file(output + '/' + mode + '/contract').hexdigest] },
  commands: commands
}) + "\n")
puts 'PASS: native Skia locale and memory checks, and AArch64 build.'
