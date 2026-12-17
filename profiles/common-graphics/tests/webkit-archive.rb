# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
require 'digest'

# Both GTK APIs use the same release. Check the recipe and its source pin
# before either test extracts an upstream file.
def webkit_source(archive)
  profile = File.expand_path('..', __dir__)
  packages = %w[www/webkit-gtk41 www/webkit-gtk60]
  entries = File.readlines(profile + '/sources.tsv', chomp: true)
                .map { |line| line.split("\t") }
                .select { |row| packages.include?(row.first) }
  raise 'Missing or duplicate WebKitGTK source.' unless entries.map(&:first).sort == packages
  raise 'WebKitGTK source pins differ.' unless entries.map { |row| row.drop(1) }.uniq.size == 1
  _, file, checksum, url = entries.first
  common = File.read(profile + '/../../pkgsrc/www/webkit-gtk41/Makefile.common')
  distname = common[/^DISTNAME=\s*(webkitgtk-\d+\.\d+\.\d+)$/, 1]
  raise 'Unexpected WebKitGTK release.' unless distname && file == "#{distname}.tar.xz" &&
    url == "https://webkitgtk.org/releases/#{file}"
  raise "Wrong #{file} archive." unless Digest::SHA256.file(archive).hexdigest == checksum
  distname
end
