# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Read one KDE release archive from the toolkit.
require 'digest'

class KdeSource
  MANIFEST = File.expand_path('../sources.tsv', __dir__)
  ROWS = File.readlines(MANIFEST, chomp: true)
             .map { |line| line.split("\t") }.group_by(&:first)

  attr_reader :filename, :directory, :version

  def initialize(owner)
    rows = ROWS.fetch(owner, [])
    abort "Expected a single source for #{owner}" unless rows.size == 1
    _, @filename, @sha256 = rows.first
    match = /\A([A-Za-z0-9_.+-]+-(\d+\.\d+\.\d+))\.tar\.xz\z/.match(@filename)
    abort "Invalid release archive for #{owner}" unless match
    @directory, @version = match.captures
  end

  def verified_archive(distfiles)
    path = File.join(distfiles, filename)
    abort "Archive hash mismatch: #{filename}" unless Digest::SHA256.file(path).hexdigest == @sha256
    path
  end
end
