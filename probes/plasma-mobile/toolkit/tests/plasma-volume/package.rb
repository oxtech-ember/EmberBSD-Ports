#!/usr/bin/env ruby
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
require_relative '../kde-source'
require 'open3'
require 'optparse'
def check(condition, message)
  abort "FAIL: #{message}" unless condition
end
def capture(*args)
  text, status = Open3.capture2e(*args)
  check(status.success?, "#{args.first}: #{text}")
  text
end
targets = {'aarch64' => {arch: 'aarch64', machine: 183},
           'amd64' => {arch: 'x86_64', machine: 62}}.freeze
target_name = 'aarch64'
target_seen = false
options = OptionParser.new do |parser|
  parser.banner = "Usage: #{$PROGRAM_NAME} [--target aarch64|amd64] PKGSRC PAQT_PREFIX PA_PREFIX DISTFILES PACKAGES"
  parser.on('--target NAME') do |name|
    check(!target_seen, 'Target is repeated')
    check(targets.key?(name), "Unsupported target: #{name.inspect}")
    target_name = name
    target_seen = true
  end
end
begin
  options.parse!(ARGV)
rescue OptionParser::ParseError => error
  abort "FAIL: #{error.message}\n#{options}"
end
abort options.to_s unless ARGV.length == 5
target = targets.fetch(target_name)
pkgsrc, paqt, pa, distfiles, packages = ARGV.map { |p| File.expand_path(p) }
workspace = KdeSource.new('x11/plasma6-plasma-workspace')
pa_source = KdeSource.new('audio/plasma6-plasma-pa')
check(pa_source.version == workspace.version, 'Workspace and Plasma PA releases differ')
expected_metadata = {'OPSYS' => 'NetBSD', 'OS_VERSION' => '11.0',
                     'MACHINE_ARCH' => target.fetch(:arch), 'OBJECT_FMT' => 'ELF'}
def target_elf(bytes, target, context)
  check(bytes.bytesize >= 64, "Truncated ELF header: #{context}")
  check(bytes.start_with?("\x7fELF".b), "Not an ELF plugin: #{context}")
  check(bytes.getbyte(4) == 2, "Unsupported ELF class: #{context}")
  check(bytes.getbyte(5) == 1, "Unsupported ELF byte order: #{context}")
  check(bytes.byteslice(18, 2).unpack1('v') == target.fetch(:machine), "Wrong ELF machine: #{context}")
end
# Inspect the real consumer, not a copied QML import list.
consumer = capture('tar', '-xOf', workspace.verified_archive(distfiles),
  "#{workspace.directory}/applets/notifications/global/PulseAudio.qml")
check(consumer.match?(/^import org\.kde\.plasma\.private\.volume\b/), 'Expected notifications volume import is missing')
bmake = ENV.fetch('BMAKE', 'bmake')
package_names = {}
dependencies = {}
%w[x11/plasma6-plasma-workspace audio/pulseaudio-qt audio/plasma6-plasma-pa].each do |recipe|
  fields = expected_metadata.keys + %w[PKGNAME DEPENDS]
  values = capture(bmake, '-C', "#{pkgsrc}/#{recipe}",
    *fields.flat_map { |key| ['-V', "${#{key}}"] }).lines.map(&:chomp)
  check(values.length == fields.length, "Incomplete target metadata in #{recipe}")
  package_names[recipe], dependencies[recipe] = values.last(2)
  expected_metadata.each_with_index do |(key, value), index|
    check(values[index] == value, "Wrong target #{key} in #{recipe}")
  end
end
depends = dependencies.fetch('x11/plasma6-plasma-workspace')
check(depends.split.include?("plasma6-plasma-pa>=#{workspace.version}:../../audio/plasma6-plasma-pa"),
  'Workspace has no runtime provider at the selected Plasma release for its volume QML import')
reverse = dependencies.fetch('audio/plasma6-plasma-pa')
check(!reverse.include?(':../../x11/plasma6-plasma-workspace'), 'Volume dependency creates a Workspace cycle')
# A stale pkgsrc +CONTENTS must not produce a metadata-only archive.
{'audio/pulseaudio-qt' => KdeSource.new('audio/pulseaudio-qt').directory,
 'audio/plasma6-plasma-pa' => "plasma6-plasma-pa-#{pa_source.version}"}.each do |owner, name|
  package = package_names.fetch(owner)
  check(package.match?(/\A#{Regexp.escape(name)}(?:nb\d+)?\z/), "Unexpected package for #{owner}: #{package}")
  plist = File.readlines("#{pkgsrc}/#{owner}/PLIST", chomp: true)
  expected = plist.reject { |line| line.empty? || line.start_with?('@') }.sort
  archived = capture('tar', '-tzf', "#{packages}/#{package}.tgz").lines.map(&:chomp)
  archived.reject! { |line| line.start_with?('+') || line.end_with?('/') }
  check(!expected.empty? && archived.sort == expected, "#{package} archive payload differs from PLIST")
  build = capture('tar', '-xOzf', "#{packages}/#{package}.tgz", '+BUILD_INFO')
  expected_metadata.each do |key, value|
    check(build.lines.grep(/^#{key}=/) == ["#{key}=#{value}\n"], "Wrong target #{key} in #{package}")
  end
end
# Resolve the installed pkg-config variable and require its advertised headers.
pc = File.read("#{paqt}/lib/pkgconfig/KF6PulseAudioQt.pc")
vars = pc.lines.map { |l| l.match(/^([A-Za-z_]+)=(.*)$/)&.captures }.compact.to_h
4.times { vars.transform_values! { |v| v.gsub(/\$\{([^}]+)\}/) { vars.fetch(Regexp.last_match(1), Regexp.last_match(0)) } } }
include_dir = vars.fetch('includedir').sub(%r{/+$}, '')
check(include_dir == '/usr/pkg/include/KF6/KF6PulseAudioQt', 'PulseAudioQt advertises the wrong include directory')
check(File.file?("#{paqt}#{include_dir.delete_prefix('/usr/pkg')}/PulseAudioQt/Context"), 'Advertised Context header is absent')
check(!pc.include?('-I/KF6PulseAudioQt'), 'Stale KF5 include path is present')
# Inspect the staged module and target plugin. This does not execute target QML.
module_dir = "#{pa}/qt6/qml/org/kde/plasma/private/volume"
qmldir = File.read("#{module_dir}/qmldir")
check(qmldir.match?(/^module org\.kde\.plasma\.private\.volume$/), 'Volume module identity differs')
plugin = qmldir[/^(?:optional )?plugin ([A-Za-z0-9_-]+)(?:\s|$)/, 1]
check(plugin, 'Volume plugin entry is missing')
check(File.file?("#{module_dir}/lib#{plugin}.so"), 'Volume plugin file is missing')
target_elf(File.binread("#{module_dir}/lib#{plugin}.so", 64), target, 'staged volume plugin')
member = "qt6/qml/org/kde/plasma/private/volume/lib#{plugin}.so"
target_elf(capture('tar', '-xOzf', "#{packages}/#{package_names.fetch('audio/plasma6-plasma-pa')}.tgz", member).b,
  target, 'archived volume plugin')
puts "PASS: #{target_name} metadata, real notifications import, runtime dependency, no cycle, installed headers, QML module and target ELF"
