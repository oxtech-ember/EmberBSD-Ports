#!/usr/bin/env ruby
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted); actual KiCad dependency selection in pkgsrc.
require 'fileutils'
require 'open3'
require 'shellwords'

abort 'Usage: kicad-protobuf.rb PREPARED_PKGSRC MAKECONF NEW_WORK' unless ARGV.length == 3
tree, makeconf = ARGV.first(2).map { |path| File.realpath(path) }
work = File.expand_path(ARGV.last)
abort 'New absolute output directory required.' unless ARGV.last.start_with?('/') && !File.exist?(work)
recipe = File.join(tree, 'cad/kicad10')
abort 'Prepared KiCad recipe is missing.' unless File.file?(File.join(recipe, 'Makefile'))
FileUtils.mkdir_p(work)
make = ENV.fetch('BMAKE', 'bmake')

query = lambda do |label, directory, mode, *args|
  command = [make, '-C', directory, "MAKECONF=#{makeconf}", "USE_CROSS_COMPILE=#{mode}", *args]
  output, err, status = Open3.capture3(*command)
  File.write(File.join(work, "#{label}.log"), output + err)
  abort "#{label}: pkgsrc metadata query failed (#{status.exitstatus})" unless status.success?
  output.lines.map { |line| Shellwords.split(line) }
end

provider = File.join(tree, 'devel/protobuf')
admin = ENV.fetch('PKG_ADMIN', 'pkg_admin')
fields = ['-V', '${BUILDLINK_API_DEPENDS.protobuf}', '-V', '${BUILDLINK_ABI_DEPENDS.protobuf}']

# Check both buildlink requirements and the package that this build can install.
valid = lambda do |values, floor, package|
  api, abi = values
  next false unless api&.include?(floor) && abi&.include?(floor)
  (api | abi).all? { |pattern| system(admin, 'pmatch', pattern, package, exception: false) }
end

{ 'native' => 'no', 'cross' => 'yes' }.each do |label, mode|
  version, package = query.call("provider-#{label}", provider, mode,
                                '-V', '${PROTOBUF_VERSION} ${PKGNAME}').first
  abort "#{label}: missing Protobuf provider" if version.to_s.empty? || package.to_s.empty?
  floor = "protobuf>=#{version}"
  values = query.call(label, recipe, mode, *fields)
  abort "#{label}: expected #{floor} and #{package}, got #{values.inspect}" unless valid.call(values, floor, package)
  puts "PASS: #{label} KiCad requires #{floor} and accepts #{package}"

  next unless mode == 'no'
  revision = package[/nb([0-9]+)$/, 1].to_i
  mutations = {
    'wrong-native' => "BUILDLINK_API_DEPENDS.protobuf=#{floor} #{floor}nb#{revision + 1}",
    'missing-provider' => 'BUILDLINK_API_DEPENDS.protobuf=protobuf>=0',
    'missing-abi' => 'BUILDLINK_ABI_DEPENDS.protobuf='
  }
  mutations.each do |name, override|
    changed = query.call(name, recipe, mode, override, *fields)
    abort "#{name}: accepted invalid dependencies" if valid.call(changed, floor, package)
    puts "PASS: rejected #{name}"
  end
end
