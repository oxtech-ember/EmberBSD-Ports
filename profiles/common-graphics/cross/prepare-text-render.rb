#!/usr/bin/env ruby
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted), installed common text/image stack acceptance.
require 'digest'
require 'fileutils'
require 'json'
require 'open3'
require 'shellwords'
require 'rubygems/package'
require 'zlib'

abort 'usage: prepare-text-render.rb CROSS_TOOLS SYSROOT HOST_PKG_CONFIG DRM_BUNDLE PANGO_ARCHIVE FONT_LICENSE NEW_WORK GRAPH_STATE PACKAGE...' unless ARGV.size >= 10
tools, sysroot, pkgconfig, base, source, license = ARGV.first(6).map { |p| File.realpath(p) }
work = File.expand_path(ARGV[6])
graph_state = File.realpath(ARGV[7])
abort 'NEW_WORK must be new and absolute' unless ARGV[6].start_with?('/') && !File.exist?(work) && !File.symlink?(work)
packages = ARGV.drop(8).map { |p| File.realpath(p) }
ports = File.expand_path('../../..', __dir__)
required = %w[devel/pango devel/glib2 devel/pcre2 converters/fribidi graphics/png graphics/freetype2 fonts/fontconfig fonts/harfbuzz graphics/cairo]
python = ENV.fetch('PYTHON', 'python3')
graph_out, graph_err, graph_status = Open3.capture3(python, ports + '/scripts/graph-packages.py', graph_state, *required)
abort 'package graph lookup failed: ' + graph_err unless graph_status.success?
graph_names = graph_out.lines.to_h { |line| path, name = line.split; [path, name] }
abort 'incomplete package graph result' unless graph_out.lines.length == required.length && graph_names.keys.sort == required.sort
identities = packages.map do |archive|
  identity = File.basename(archive, '.tgz')
  contents = build = nil
  Zlib::GzipReader.open(archive) do |gzip|
    Gem::Package::TarReader.new(gzip) do |tar|
      tar.each do |entry|
        contents = entry.read if entry.full_name == '+CONTENTS'
        build = entry.read if entry.full_name == '+BUILD_INFO'
      end
    end
  end
  abort 'package archive metadata is incomplete: ' + identity unless contents && build
  names = contents.lines.grep(/^@name /).map { |line| line.delete_prefix('@name ').strip }
  paths = build.lines.grep(/^PKGPATH=/).map { |line| line.delete_prefix('PKGPATH=').strip }
  abort 'package archive identity mismatch: ' + identity unless names == [identity] && paths.length == 1 && graph_names[paths.first] == identity
  [paths.first, identity]
end.to_h
abort 'package inputs do not match the selected graph' unless identities.keys.sort == required.sort && packages.length == required.length
pin = File.readlines(ports + '/profiles/common-graphics/sources.tsv', chomp: true).map { |line| line.split("\t") }.find { |row| row[0] == 'devel/pango' && row[1] == File.basename(source) }
abort 'Pango fixture source is not the canonical recipe input' unless pin && pin[2] == Digest::SHA256.file(source).hexdigest
pango_source_name = File.basename(source).sub(/\.tar\.xz\z/, '')
abort 'DejaVu license mismatch' unless Digest::SHA256.file(license).hexdigest == '7a083b136e64d064794c3419751e5c7dd10d2f64c108fe5ba161eae5e5958a93'
owner = File.dirname(File.realpath(__FILE__))
cc, readelf = %w[gcc readelf].map { |n| tools + '/bin/aarch64--netbsd-' + n }
verifier = base + '/run-mesa-package-tests.sh'
abort 'base bundle/sysroot verification failed' unless system('sh', verifier, '--verify-sysroot', base, sysroot)
inputs = [__FILE__, ports + '/scripts/graph-packages.py', graph_state + '/packages', ports + '/profiles/common-graphics/sources.tsv',
          owner + '/text-render.c', owner + '/run-text-render.sh',
          source, license, cc, readelf, pkgconfig, verifier, base + '/artifacts.sha256',
          *%w[mesa-package-files.sha256 mesa-package-links.tsv runtime-libraries.sha256].map { |n| base + '/' + n }, *packages]
hashes = inputs.to_h { |p| [p, Digest::SHA256.file(p).hexdigest] }
bundle = work + '/bundle'
FileUtils.mkdir_p([bundle + '/bin', bundle + '/source', bundle + '/fixtures'])
FileUtils.cp(verifier, bundle)
FileUtils.cp(owner + '/run-text-render.sh', bundle)
FileUtils.cp(owner + '/text-render.c', bundle + '/source')
FileUtils.cp(license, bundle + '/fixtures/DejaVu-LICENSE')
font, err, status = Open3.capture3('tar', '-xJOf', source, pango_source_name + '/tests/fonts/DejaVuSans.ttf')
abort "font extraction failed: #{err}" unless status.success? && font.bytesize > 100_000
File.binwrite(bundle + '/fixtures/DejaVuSans.ttf', font)
File.write(bundle + '/fixtures/fonts.conf', "<?xml version=\"1.0\"?><!DOCTYPE fontconfig SYSTEM \"urn:fontconfig:fonts.dtd\"><fontconfig></fontconfig>\n")
File.write(bundle + '/source/fixture-provenance.txt', <<~TEXT)
  Font: unmodified tests/fonts/DejaVuSans.ttf from #{pango_source_name} release archive
  #{pin[3]}
  Archive SHA256: #{Digest::SHA256.file(source).hexdigest}
  Font SHA256: #{Digest::SHA256.hexdigest(font)}
  Full unchanged font license:
  https://raw.githubusercontent.com/dejavu-fonts/dejavu-fonts/version_2_37/LICENSE
  License SHA256: #{Digest::SHA256.file(license).hexdigest}
TEXT
files = File.readlines(base + '/mesa-package-files.sha256').to_h { |l| h,p=l.chomp.split(/  /,2); [p,h] }
links = File.readlines(base + '/mesa-package-links.tsv').to_h { |l| l.chomp.split("\t",2) }
runtime = File.readlines(base + '/runtime-libraries.sha256').to_h { |l| h,p=l.chomp.split(/  /,2); [p,h] }
packages.each do |archive|
  identity = File.basename(archive, '.tgz')
  identified = false
  Zlib::GzipReader.open(archive) do |gzip|
    Gem::Package::TarReader.new(gzip) do |tar|
      tar.each do |entry|
        next if entry.directory? || entry.header.typeflag == 'x'
        name = entry.full_name
        if name.start_with?('+')
          if %w[+CONTENTS +BUILD_INFO].include?(name)
            data = entry.read
            if name == '+CONTENTS'
              abort 'package identity mismatch' unless data.include?("@name #{identity}\n")
              identified = true
            end
            File.write(bundle + '/source/' + identity + '.' + name.delete_prefix('+'), data)
          end
          next
        end
        abort 'unsafe package member' if name.start_with?('/') || name.split('/').include?('..')
        target = '/usr/pkg/' + name
        installed = sysroot + target
        if entry.file?
          hash = Digest::SHA256.hexdigest(entry.read)
          abort "installed file mismatch: #{target}" unless File.file?(installed) && Digest::SHA256.file(installed).hexdigest == hash
          files[target] = hash
          runtime[target] = hash if File.binread(installed, 4) == "\x7fELF"
        elsif entry.header.typeflag == '2'
          abort "installed link mismatch: #{target}" unless File.symlink?(installed) && File.readlink(installed) == entry.header.linkname
          links[target] = entry.header.linkname
          if File.file?(installed)
            hash = Digest::SHA256.file(installed).hexdigest
            files[target] = hash
            runtime[target] = hash if File.binread(installed, 4) == "\x7fELF"
          end
        else
          abort "unsupported package member: #{name}"
        end
      end
    end
  end
  abort 'package identity absent' unless identified
end
%w[mesa-package-files.sha256 runtime-libraries.sha256].zip([files,runtime]).each do |name,data|
  File.write(bundle + '/' + name, data.sort.map { |p,h| "#{h}  #{p}\n" }.join)
end
File.write(bundle + '/mesa-package-links.tsv', links.sort.map { |p,t| "#{p}\t#{t}\n" }.join)

def run(log, env, *command)
  File.write(log + '.command', Shellwords.join(command) + "\n")
  out,err,status = Open3.capture3(env, *command)
  File.write(log, out + err)
  abort "command failed: #{log}" unless status.success?
  out.strip
end

prefix = sysroot + '/usr/pkg'
env = {'PKG_CONFIG_PATH'=>'', 'PKG_CONFIG_LIBDIR'=>prefix+'/lib/pkgconfig:'+prefix+'/share/pkgconfig:'+sysroot+'/usr/lib/pkgconfig', 'PKG_CONFIG_SYSROOT_DIR'=>sysroot}
seen, closure, missing = {}, [], []
runtime.each do |path, hash|
  next if seen[hash]
  seen[hash] = true
  text = run(bundle + '/source/closure-' + seen.size.to_s + '.log', {}, readelf, '-d', sysroot + path)
  text.scan(/\(NEEDED\).*\[([^\]]+)\]/).flatten.each do |name|
    provider = runtime.keys.find { |p| File.basename(p) == name }
    provider ||= ["/usr/lib/#{name}", "/lib/#{name}"].find { |p| File.file?(sysroot + p) }
    missing << "#{path}: #{name}" unless provider
    closure << [path, name, provider || 'MISSING'].join("\t")
  end
end
File.write(bundle + '/source/recursive-needed.tsv', closure.join("\n") + "\n")
abort "unrecorded recursive dependencies:\n#{missing.join("\n")}" unless missing.empty?
abort 'wrong target compiler' unless run(bundle+'/source/compiler-target.log', {}, cc, '-dumpmachine') == 'aarch64--netbsd'
package_version = lambda do |path, base_name|
  name = graph_names.fetch(path)
  version = name.delete_prefix(base_name + '-').sub(/nb[0-9]+\z/, '')
  abort 'invalid package version in graph: ' + name unless version.match?(/\A[0-9]+(?:\.[0-9]+)*\z/)
  version
end
modules = {'pangocairo'=>package_version.call('devel/pango', 'pango'), 'pangoft2'=>package_version.call('devel/pango', 'pango'),
  'glib-2.0'=>package_version.call('devel/glib2', 'glib2'), 'harfbuzz'=>package_version.call('fonts/harfbuzz', 'harfbuzz'),
  'cairo'=>package_version.call('graphics/cairo', 'cairo'), 'fontconfig'=>package_version.call('fonts/fontconfig', 'fontconfig'), 'freetype2'=>'26.6.20'}
modules.each do |name,version|
  actual = run(bundle+'/source/version-'+name+'.log', env, pkgconfig, '--modversion', name)
  abort "wrong #{name} version: #{actual}" unless actual == version
end
flags = Shellwords.split(run(bundle+'/source/pkgconfig.log', env, pkgconfig, '--cflags', '--libs', *modules.keys))
binary = bundle + '/bin/text-render'
command = [cc, "--sysroot=#{sysroot}", '-std=c11', '-O2', '-fPIC', '-pie', '-Wall', '-Wextra', '-Werror',
           bundle+'/source/text-render.c', *flags, '-pthread', "-Wl,-rpath-link,#{prefix}/lib", "-Wl,-rpath-link,#{prefix}/gcc16/lib",
           '-Wl,-rpath,/usr/pkg/lib', '-Wl,-rpath,/usr/pkg/gcc16/lib', '-o', binary]
run(bundle+'/source/compile.log', {}, *command)
controls = {
  'no-draw' => ["\tpango_cairo_show_layout(cr, layout);", "\t/* Negative control: deliberately omit drawing. */"],
  'no-ligature' => ['enabled ? "liga=1" : "liga=0"', '"liga=0"']
}
controls.each do |name, (old, replacement)|
  original = File.read(bundle+'/source/text-render.c')
  abort "ambiguous negative control: #{name}" unless original.scan(old).length == 1
  control = bundle+'/source/control-'+name+'.c'
  File.write(control, original.sub(old, replacement))
  args = command.map { |p| p == bundle+'/source/text-render.c' ? control : p }
  args[args.index('-o') + 1] = bundle+'/bin/control-'+name
  run(bundle+'/source/control-'+name+'.compile.log', {}, *args)
end
header = File.binread(binary,20)
abort 'not AArch64 ELF' unless header.byteslice(0,6) == "\x7fELF\x02\x01" && header.byteslice(18,2).unpack1('v') == 183
elf = run(bundle+'/source/elf.log', {}, readelf, '-d', binary)
paths = elf.scan(/\((?:RPATH|RUNPATH)\).*\[([^\]]+)\]/).flatten.flat_map { |p| p.split(':') }
abort 'noncanonical rpath' unless paths.sort == %w[/usr/pkg/gcc16/lib /usr/pkg/lib]
elf.scan(/\(NEEDED\).*\[([^\]]+)\]/).flatten.each do |name|
  abort "unrecorded consumer dependency: #{name}" unless runtime.keys.any? { |p| File.basename(p) == name } || %w[/lib /usr/lib].any? { |p| File.file?(sysroot+p+'/'+name) }
end
File.write(bundle+'/source/inputs.sha256', hashes.map { |p,h| "#{h}  #{p}\n" }.join)
hashes.each { |p,h| abort "input changed: #{p}" unless Digest::SHA256.file(p).hexdigest == h }
artifacts = Dir.glob(bundle+'/**/*').select { |p| File.file?(p) }.sort
File.write(bundle+'/artifacts.sha256', artifacts.map { |p| "#{Digest::SHA256.file(p).hexdigest}  #{p.delete_prefix(bundle+'/')}\n" }.join)
abort 'final bundle/sysroot verification failed' unless system('sh', bundle+'/run-mesa-package-tests.sh', '--verify-sysroot', bundle, sysroot)
archive = work + '/text-render.tar.gz'
abort 'archive failed' unless system({'COPYFILE_DISABLE'=>'1'}, 'tar', '--no-xattrs', '-czf', archive, '-C', bundle, '.')
puts "#{Digest::SHA256.file(archive).hexdigest}  #{archive}"
