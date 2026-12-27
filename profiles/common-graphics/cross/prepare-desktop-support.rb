#!/usr/bin/env ruby
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted), installed libsfdo and session D-Bus acceptance.
require 'digest'
require 'fileutils'
require 'open3'
require 'shellwords'
abort 'usage: prepare-desktop-support.rb CROSS_TOOLS SYSROOT HOST_PKG_CONFIG TEXT_BUNDLE LIBSFDO_ARCHIVE NEW_WORK GRAPH_STATE' unless ARGV.size == 7
tools, root, pc, base, archive = ARGV.first(5).map { |p| File.realpath(p) }
work = File.expand_path(ARGV[5])
graph_state = File.realpath(ARGV[6])
abort 'NEW_WORK must be new and absolute' unless ARGV[5].start_with?('/') && !File.exist?(work) && !File.symlink?(work)
owner = File.dirname(File.realpath(__FILE__))
ports = File.expand_path('../../..', __dir__)
required = %w[devel/libsfdo sysutils/dbus]
python = ENV.fetch('PYTHON', 'python3')
graph_out, graph_err, graph_status = Open3.capture3(python, ports + '/scripts/graph-packages.py', graph_state, *required)
abort 'package graph lookup failed: ' + graph_err unless graph_status.success?
graph_names = graph_out.lines.to_h { |line| path, name = line.split; [path, name] }
abort 'incomplete package graph result' unless graph_out.lines.length == required.length && graph_names.keys.sort == required.sort
pin = File.readlines(ports + '/profiles/common-graphics/sources.tsv', chomp: true).map { |line| line.split("\t") }.find do |row|
  row[0] == 'devel/libsfdo' && row[1] == File.basename(archive)
end
abort 'libsfdo archive does not match the canonical recipe pin' unless pin && Digest::SHA256.file(archive).hexdigest == pin[2]
libsfdo_version = graph_names.fetch('devel/libsfdo').delete_prefix('libsfdo-').sub(/nb[0-9]+\z/, '')
abort 'invalid libsfdo graph package name' unless libsfdo_version.match?(/\A[0-9]+(?:\.[0-9]+)*\z/)
cc, elf = %w[gcc readelf].map { |n| tools + '/bin/aarch64--netbsd-' + n }
helpers = %w[run-desktop-support.sh desktop-session-bus.sh]
inputs = [__FILE__, ports + '/scripts/graph-packages.py', graph_state + '/packages',
          ports + '/profiles/common-graphics/sources.tsv', archive, cc, elf, pc, base+'/artifacts.sha256',
          *helpers.map { |n| owner+'/'+n }]
hashes = inputs.to_h { |p| [p, Digest::SHA256.file(p).hexdigest] }
abort 'base verification failed' unless system('sh', base+'/run-mesa-package-tests.sh', '--verify-sysroot', base, root)
graph_names.values.each do |name|
  metadata = base+'/source/'+name+'.CONTENTS'
  contents = File.file?(metadata) ? File.read(metadata) : ''
  abort "missing installed package: #{name}" unless contents.lines.grep(/^@name /).map { |line| line.delete_prefix('@name ').strip } == [name]
end
FileUtils.mkdir_p(work)
bundle = work+'/bundle'
FileUtils.cp_r(base, bundle)
FileUtils.rm(bundle+'/artifacts.sha256')
helpers.each { |n| FileUtils.cp(owner+'/'+n, bundle+'/'+n) }
source = bundle+'/source/libsfdo'
FileUtils.mkdir_p(source)
abort 'source extraction failed' unless system('tar', '-xzf', archive, '--strip-components=1', '-C', source)
# Keep the full unchanged upstream license, tests, headers and fixture provenance.
File.write(bundle+'/source/desktop-provenance.txt', "libsfdo #{libsfdo_version}: unchanged upstream tests and fixtures\n#{pin[3]}\nSHA256: #{Digest::SHA256.file(archive).hexdigest}\n")
def run(log, env, *args)
  File.write(log+'.command', Shellwords.join(args)+"\n")
  out, err, status = Open3.capture3(env, *args)
  File.write(log, out+err)
  abort "command failed: #{log}" unless status.success?
  out.strip
end
abort 'wrong compiler target' unless run(work+'/compiler.log', {}, cc, '-dumpmachine') == 'aarch64--netbsd'
prefix = root+'/usr/pkg'
env = {'PKG_CONFIG_PATH'=>'', 'PKG_CONFIG_LIBDIR'=>prefix+'/lib/pkgconfig:'+prefix+'/share/pkgconfig', 'PKG_CONFIG_SYSROOT_DIR'=>root}
%w[basedir desktop-file desktop icon].each do |name|
  mod = 'libsfdo-'+name
  abort 'wrong libsfdo version' unless run(work+'/'+name+'.version', env, pc, '--modversion', mod) == libsfdo_version
  flags = Shellwords.split(run(work+'/'+name+'.pc', env, pc, '--cflags', '--libs', mod))
  binary = bundle+'/bin/sfdo-'+name
  run(bundle+'/source/sfdo-'+name+'.compile', {}, cc, "--sysroot=#{root}", '-D_NETBSD_SOURCE', '-std=gnu11', '-O2', '-fPIC', '-pie', '-I'+source+'/include',
      source+'/tests/'+name+'.c', *flags, '-Wl,-rpath-link,'+prefix+'/lib', '-Wl,-rpath,/usr/pkg/lib', '-o', binary)
  header = File.binread(binary,20)
  abort 'wrong ELF architecture' unless header.byteslice(0,6) == "\x7fELF\x02\x01" && header.byteslice(18,2).unpack1('v') == 183
  dynamic = run(bundle+'/source/sfdo-'+name+'.elf', {}, elf, '-d', binary)
  abort 'wrong runtime path' unless dynamic.scan(/\((?:RPATH|RUNPATH)\).*\[([^\]]+)\]/).flatten == ['/usr/pkg/lib']
  abort 'missing installed library dependency' unless dynamic.include?("[#{mod}.so.0]")
end
File.write(bundle+'/source/desktop-inputs.sha256', hashes.map { |p,h| "#{h}  #{p}\n" }.join)
hashes.each { |p,h| abort "input changed: #{p}" unless Digest::SHA256.file(p).hexdigest == h }
files = Dir.glob(bundle+'/**/*', File::FNM_DOTMATCH).select { |p| File.file?(p) }.sort
File.write(bundle+'/artifacts.sha256', files.map { |p| "#{Digest::SHA256.file(p).hexdigest}  #{p.delete_prefix(bundle+'/')}\n" }.join)
abort 'final verification failed' unless system('sh', bundle+'/run-mesa-package-tests.sh', '--verify-sysroot', bundle, root)
tar = work+'/desktop-support.tar.gz'
abort 'archive failed' unless system({'COPYFILE_DISABLE'=>'1'}, 'tar', '--no-xattrs', '-czf', tar, '-C', bundle, '.')
puts "#{Digest::SHA256.file(tar).hexdigest}  #{tar}"
