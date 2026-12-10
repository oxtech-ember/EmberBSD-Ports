#!/usr/bin/env ruby
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted); ordinary package source and host-tool checks.
require 'digest'
require 'fileutils'
require 'json'
require 'open3'
require 'shellwords'

abort 'Usage: protobuf-source.rb EXPORTED_PKGSRC MAKECONF DISTFILES HOST_PROTOC NEW_WORK' unless ARGV.length == 5
tree, makeconf, distfiles, protoc = ARGV.take(4).map { |path| File.realpath(path) }
work = File.expand_path(ARGV[4])
abort 'Use absolute portable paths.' unless [tree, makeconf, distfiles, protoc, work].all? { |p| p.match?(%r{\A/[A-Za-z0-9_./-]+\z}) }
abort 'Output exists.' if File.exist?(work) || File.symlink?(work)
version = '37.0'
distname = "protobuf-#{version}"
owner = tree + '/devel/protobuf'
archive = distfiles + "/#{distname}.tar.gz"
distinfo = owner + '/distinfo'
patches = Dir.glob(owner + '/patches/patch-*').sort
declared = File.readlines(distinfo).filter_map do |line|
  line[/^SHA1 \((patch-[^)]+)\) = [0-9a-f]+$/, 1]
end
abort 'Exported patch series differs from distinfo.' unless !patches.empty? &&
  patches.map { |path| File.basename(path) } == declared.sort &&
  patches.all? { |path| File.file?(path) && !File.symlink?(path) }
FileUtils.mkdir_p(work + '/package')
commands = []
run = lambda do |name, argv, env = {}, expected = 0|
  stdout, stderr, status = Open3.capture3({ 'LC_ALL' => 'C' }.merge(env), *argv)
  File.write(work + '/' + name + '.stdout', stdout)
  File.write(work + '/' + name + '.stderr', stderr)
  commands << { name: name, argv: argv, status: status.exitstatus }
  File.write(work + '/commands.json', JSON.pretty_generate(commands) + "\n")
  abort "Unexpected #{name} status #{status.exitstatus}" unless expected == :nonzero ? !status.success? : status.exitstatus == expected
  stdout
end
bmake = ENV.fetch('BMAKE', 'bmake')
make = [bmake, '-C', tree + '/devel/protobuf', "MAKECONF=#{makeconf}",
        "WRKDIR=#{work}/package", "WRKOBJDIR=#{work}/objects", "PACKAGES=#{work}/packages",
        "DISTDIR=#{distfiles}", '_PKGSRC_BARRIER=yes']
metadata = %w[PKGNAME PKG_FAIL_REASON WRKSRC CONFIGURE_ARGS CMAKE_CONFIGURE_ARGS DEPENDS TOOL_DEPENDS USE_CROSS_COMPILE OPSYS].to_h do |name|
  [name, run.call('metadata-' + name, make + ['show-var', "VARNAME=#{name}"]).strip]
end
abort 'Wrong recipe metadata.' unless metadata['PKGNAME'] == distname && metadata['PKG_FAIL_REASON'].empty?
abort 'Non-private source path.' unless metadata['WRKSRC'] == work + '/package/' + distname
%w[-Dprotobuf_LOCAL_DEPENDENCIES_ONLY=ON -Dprotobuf_BUILD_SHARED_LIBS=ON].each do |flag|
  abort "Missing #{flag}" unless Shellwords.split(metadata['CMAKE_CONFIGURE_ARGS']).include?(flag)
end
run.call('archive-checksum', make + ['checksum'])
run.call('extract', ['tar', '-xzf', archive, '-C', work + '/package'])
run.call('pkgsrc-patch', make + ['do-pkgsrc-patch'])
# Independently apply the declared series to untouched release files.
FileUtils.mkdir_p(work + '/reference')
run.call('reference-extract', ['tar', '-xzf', archive, '-C', work + '/reference'])
expected = work + '/reference/' + distname
actual = metadata['WRKSRC']
patch = ENV.fetch('PATCH', 'patch')
patches.each do |path|
  run.call(File.basename(path), [patch, '-d', expected, '-p0', '-F', '0', '-f', '-i', path])
end
# Compare release inputs, not implementation-specific GNU/BSD patch backups.
# Real upstream .orig files, if any, remain in this archive-derived list.
listed = run.call('archive-file-list', ['tar', '-tzf', archive]).lines.map(&:strip)
files = listed.filter_map do |entry|
  abort 'Unexpected archive path.' unless entry.start_with?(distname + '/')
  path = expected + '/' + entry.delete_prefix(distname + '/')
  path if File.file?(path)
end
files.each do |path|
  relative = path.delete_prefix(expected + '/')
  abort "Prepared source differs: #{relative}" unless File.file?(actual + '/' + relative) && File.binread(path) == File.binread(actual + '/' + relative)
end

# Exercise the actual libphonenumber consumer without installing dependencies.
host_make = [bmake, '-C', tree + '/comms/libphonenumber', "MAKECONF=#{makeconf}",
             "WRKDIR=#{work}/host-work", '_PKGSRC_BARRIER=yes']
default = run.call('host-default-dependency', host_make + ['show-var', 'VARNAME=TOOL_DEPENDS'])
pattern = "#{distname}{,nb[0-9]*}:../../devel/protobuf"
abort 'Missing actual default native dependency.' unless Shellwords.split(default).include?(pattern)
default_config = run.call('host-default-arguments', host_make + ['show-var', 'VARNAME=CMAKE_CONFIGURE_ARGS'])
toolbase = run.call('host-toolbase', host_make + ['show-var', 'VARNAME=TOOLBASE']).strip
abort 'CMake does not use the default native compiler.' unless
  !toolbase.empty? && Shellwords.split(default_config).include?("-DPROTOC_BIN:FILEPATH=#{toolbase}/bin/protoc")
sha = Digest::SHA256.file(protoc).hexdigest
explicit = ["EMBERBSD_BUILD_PROTOC=#{protoc}", "EMBERBSD_BUILD_PROTOC_SHA256=#{sha}"]
selected = run.call('host-explicit-dependency', host_make + explicit + ['show-var', 'VARNAME=TOOL_DEPENDS'])
abort 'Explicit provider retains recursive host dependency.' if Shellwords.split(selected).any? { |value| value.end_with?(':../../devel/protobuf') }
explicit_config = run.call('host-explicit-arguments', host_make + explicit + ['show-var', 'VARNAME=CMAKE_CONFIGURE_ARGS'])
abort 'CMake does not use the verified explicit compiler.' unless
  Shellwords.split(explicit_config).include?("-DPROTOC_BIN:FILEPATH=#{protoc}")
run.call('host-real-positive', host_make + explicit + ['protobuf-host-tool-check'])
run.call('host-wrong-hash', host_make + ["EMBERBSD_BUILD_PROTOC=#{protoc}", 'EMBERBSD_BUILD_PROTOC_SHA256=' + '0' * 64, 'protobuf-host-tool-check'], {}, :nonzero)
run.call('host-malformed-hash', host_make + ["EMBERBSD_BUILD_PROTOC=#{protoc}", 'EMBERBSD_BUILD_PROTOC_SHA256=xyz', 'protobuf-host-tool-check'], {}, :nonzero)
missing = run.call('host-missing-hash', host_make + ["EMBERBSD_BUILD_PROTOC=#{protoc}", 'show-var', 'VARNAME=PKG_FAIL_REASON'])
abort 'Missing hash not rejected.' unless missing.include?('EMBERBSD_BUILD_PROTOC_SHA256')
# This negative executable deliberately has the wrong version. It cannot satisfy
# the positive test and is never used as a package or generator provider.
wrong = work + '/wrong-version'
File.write(wrong, "#!/bin/sh\nprintf '%s\\n' 'libprotoc 36.2'\n")
File.chmod(0755, wrong)
run.call('host-wrong-version', host_make + ["EMBERBSD_BUILD_PROTOC=#{wrong}", "EMBERBSD_BUILD_PROTOC_SHA256=#{Digest::SHA256.file(wrong).hexdigest}", 'protobuf-host-tool-check'], {}, :nonzero)
File.write(wrong, "#!/bin/sh\nprintf '%s\\n' 'libprotoc #{version}'\nexit 1\n")
run.call('host-failed-version-command', host_make + ["EMBERBSD_BUILD_PROTOC=#{wrong}", "EMBERBSD_BUILD_PROTOC_SHA256=#{Digest::SHA256.file(wrong).hexdigest}", 'protobuf-host-tool-check'], {}, :nonzero)
File.write(work + '/result.json', JSON.pretty_generate({
  scope: 'Actual pkgsrc checksum/patch and host-protoc checks; no package install or target execution.',
  metadata: metadata, compared_source_files: files.size, host_protoc: protoc, host_protoc_sha256: sha,
  inputs: (patches + [tree + '/devel/protobuf/Makefile', tree + '/devel/protobuf/host-protoc.mk', tree + '/comms/libphonenumber/Makefile', distinfo, archive, makeconf]).to_h { |p| [p, Digest::SHA256.file(p).hexdigest] }
}) + "\n")
puts "PASS: protobuf #{version} metadata, #{patches.size} patches, #{files.size} source files and real host-protoc selection."
