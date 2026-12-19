#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). The export keeps one version of each family.
set -eu
[ "$#" = 2 ] || { echo "Usage: $0 EXPORTED_PKGSRC NEW_WORK" >&2; exit 2; }
pkgsrc=$1 work=$2
bmake=${BMAKE:-bmake}
mkdir "$work"
for kept in cad/kicad10 lang/python315 lang/lua55 lang/gcc16-libs lang/go127 lang/php86 \
    lang/ruby40 lang/openjdk21 databases/postgresql18-client \
    databases/mariadb118-client security/openssl lang/tcl x11/tk print/poppler-qt6 \
    graphics/opencv graphics/opencv-contrib www/nginx www/firefox www/firefox-l10n; do
    [ -d "$pkgsrc/$kept" ] || { echo "Missing kept $kept" >&2; exit 1; }
done
for old in cad/kicad lang/python314 lang/lua54 lang/gcc10-libs lang/go126 lang/php85 \
    lang/ruby34 lang/openjdk17 databases/postgresql17-client \
    databases/mariadb114-client databases/mysql80-client security/libressl \
    lang/tcl90 x11/tk90 print/poppler-qt5 local-robotics/opencv5 \
    graphics/opencv-contrib-face www/nginx-devel www/firefox-esr www/firefox153 www/firefox153-l10n; do
    [ ! -e "$pkgsrc/$old" ] || { echo "Old version $old exported" >&2; exit 1; }
    if grep -Eq "^SUBDIR[+]?=[[:space:]]+${old#*/}\$" "$pkgsrc/${old%/*}/Makefile"; then
        echo "Old version $old listed in ${old%/*}/Makefile" >&2; exit 1
    fi
done
printf 'BSD_PKG_MK=\tyes\n.include "%s/EMBERBSD-DEFAULTS-MK.CONF"\nall:\n' "$pkgsrc" \
    > "$work/Makefile"
reason() {
    "$bmake" -f "$work/Makefile" PKGPATH="$1" -v PKG_FAIL_REASON
}
for old in cad/kicad lang/python314 lang/lua54 lang/gcc15 databases/postgresql17-client \
    databases/mysql80-client security/libressl lang/go126 lang/php85 lang/tcl90 \
    x11/tk90 print/poppler-qt5 local-robotics/opencv5 graphics/opencv-contrib-face www/nginx-devel www/firefox-esr www/firefox153 www/firefox153-l10n; do
    reason "$old" | grep -Fq 'EmberBSD keeps only' ||
        { echo "Guard accepted $old" >&2; exit 1; }
done
for kept in cad/kicad10 cad/kicad-symbols cad/kicad-footprints cad/kicad-templates \
    cad/kicad-packages3d lang/python315 lang/lua55 lang/gcc16-libs databases/postgresql18-server \
    databases/mariadb118-server net/wireshark lang/go127 lang/go-bin lang/php86 \
    lang/tcl x11/tk lang/tclx x11/tktable graphics/opencv graphics/opencv-contrib www/nginx www/firefox www/firefox-l10n; do
    [ -z "$(reason "$kept")" ] || { echo "Guard rejected $kept" >&2; exit 1; }
done
# The exported version knobs default to and accept only the kept versions.
for knob in lang/lua/luaversion.mk:LUA_VERSION_DEFAULT:55 \
    lang/lua/luaversion.mk:LUA_VERSIONS_ACCEPTED:55 \
    lang/python/pyversion.mk:PYTHON_VERSIONS_ACCEPTED:315 \
    lang/php/phpversion.mk:PHP_VERSIONS_ACCEPTED:86 \
    mk/pgsql.buildlink3.mk:PGSQL_VERSIONS_ACCEPTED:18 \
    mk/mysql.buildlink3.mk:MYSQL_VERSIONS_ACCEPTED:mariadb118 \
    lang/nodejs/nodeversion.mk:NODE_VERSIONS_ACCEPTED:26 \
    mk/bdb.buildlink3.mk:BDB_DEFAULT:db18; do
    file=${knob%%:*} rest=${knob#*:}
    grep -Eq "^${rest%%:*}[?]=[[:space:]]+${rest#*:}\$" "$pkgsrc/$file" ||
        { echo "$file does not offer only ${rest#*:} in ${rest%%:*}" >&2; exit 1; }
done
# Berkeley DB: db18, plus the built-in db-1.85 interface where there is one.
grep -Eq '^_BDB_PKGS[?]=[[:space:]]+db1 db18$' "$pkgsrc/mk/bdb.buildlink3.mk" ||
    { echo "mk/bdb.buildlink3.mk offers more than db1 and db18" >&2; exit 1; }
# Check the selected point release against its archive.
ruby_version=$(awk '$1 == "RUBY40_VERSION=" { print $2 }' "$pkgsrc/lang/ruby/rubyversion.mk")
printf '%s\n' "$ruby_version" | grep -Eq '^4[.]0[.][0-9]+$' &&
    grep -Fq "SHA512 (ruby-$ruby_version.tar.xz) = " "$pkgsrc/lang/ruby40/distinfo" ||
    { echo "Ruby 4.0 version and source archive differ" >&2; exit 1; }
# Select only Rails 8.1. Reject consumers that require a previous branch.
rails81="devel/ruby-activesupport81 devel/ruby-activemodel81 devel/ruby-activejob81
    databases/ruby-activerecord81 www/ruby-actionview81 www/ruby-actionpack81
    www/ruby-actioncable81 devel/ruby-railties81 devel/ruby-activestorage81
    mail/ruby-actionmailer81 mail/ruby-actionmailbox81 textproc/ruby-actiontext81
    www/ruby-rails81 www/ruby-action_text-trix"
for kept in $rails81; do
    [ -f "$pkgsrc/$kept/PLIST" ] || { echo "Missing kept $kept" >&2; exit 1; }
    [ -z "$(reason "$kept")" ] || { echo "Guard rejected $kept" >&2; exit 1; }
done
for old in www/ruby-rails72 www/ruby-rails80 devel/ruby-railties72 \
    devel/ruby-activesupport80 textproc/ruby-actiontext72 mail/ruby-roadie-rails32 \
    mail/ruby-roadie-rails33 www/ruby-propshaft11; do
    [ ! -e "$pkgsrc/$old" ] || { echo "Old version $old exported" >&2; exit 1; }
    reason "$old" | grep -Fq 'EmberBSD keeps only' ||
        { echo "Guard accepted $old" >&2; exit 1; }
done
for line in 'RUBY_RAILS81_VERSION[?]=[[:space:]]+8[.]1[.][0-9]+([.][0-9]+)?' \
    'RUBY_RAILS_DEFAULT[?]=[[:space:]]+81' 'RUBY_RAILS_SUPPORTED=[[:space:]]+81' \
    'PKG_FAIL_REASON[+]=[[:space:]]+"EmberBSD keeps only Rails .*'; do
    grep -Eq "^$line\$" "$pkgsrc/lang/ruby/rails.mk" ||
        { echo "lang/ruby/rails.mk lacks $line" >&2; exit 1; }
done
! grep -Eq '^RUBY_RAILS(72|80)_VERSION' "$pkgsrc/lang/ruby/rails.mk" ||
    { echo "lang/ruby/rails.mk offers an old Rails" >&2; exit 1; }
rails_version=$(awk '$1 == "RUBY_RAILS81_VERSION?=" { print $2 }' "$pkgsrc/lang/ruby/rails.mk")
grep -Fq "SHA512 (rails-$rails_version.gem) = " "$pkgsrc/www/ruby-rails81/distinfo" ||
    { echo "Rails 8.1 version and source archive differ" >&2; exit 1; }
# with_advisory_lock 7.6.0 runs on Ruby 4.0; its recipe accepted only 3.3 and 3.4.
wal=databases/ruby-with_advisory_lock
! grep -q "^RUBY_VERSIONS_ACCEPTED=" "$pkgsrc/$wal/Makefile" ||
    { echo "$wal accepts only some Ruby versions" >&2; exit 1; }
[ -z "$(reason "$wal")" ] || { echo "Guard rejected $wal" >&2; exit 1; }
# Redmine 7.0 runs on Ruby 4.0 and Rails 8.1; Redmine 6.0 and 6.1 accepted only
# Ruby 3.3 and 3.4 and Rails 7.2, and their plugins and themes pinned Ruby 3.3.
rm70=devel/ruby-redmine70
[ -f "$pkgsrc/$rm70/PLIST" ] || { echo "Missing kept $rm70" >&2; exit 1; }
grep -Eq '^RUBY_RAILS_ACCEPTED=[[:space:]]+81$' "$pkgsrc/$rm70/Makefile" ||
    { echo "$rm70 does not accept Rails 81" >&2; exit 1; }
grep -Eq '^RM_VERSIONS_SUPPORTED[?]=[[:space:]]+70$' "$pkgsrc/devel/ruby-redmine/redmine.mk" ||
    { echo "devel/ruby-redmine/redmine.mk does not select Redmine 70" >&2; exit 1; }
for p in $rm70 meta-pkgs/ruby-redmine-plugins meta-pkgs/ruby-redmine-themes; do
    ! grep -q '^RUBY_VERSIONS_ACCEPTED=' "$pkgsrc/$p"/Makefile* ||
        { echo "$p accepts only some Ruby versions" >&2; exit 1; }
    [ -z "$(reason "$p")" ] || { echo "Guard rejected $p" >&2; exit 1; }
done
for old in devel/ruby-redmine60 devel/ruby-redmine61 textproc/ruby-commonmarker0 \
    textproc/ruby-commonmarker23 net/ruby-net-imap; do
    [ ! -e "$pkgsrc/$old" ] || { echo "Old version $old exported" >&2; exit 1; }
    reason "$old" | grep -Fq 'EmberBSD keeps only' ||
        { echo "Guard accepted $old" >&2; exit 1; }
done
old_rails=$(find "$pkgsrc" -mindepth 3 -maxdepth 3 -name Makefile \
    -exec grep -lE '^RUBY_RAILS_ACCEPTED=.*(72|80)' {} +) || :
[ -z "$old_rails" ] || { echo "Accept only an old Rails: $old_rails" >&2; exit 1; }
echo 'PASS: the export and the guard keep one version of each family.'
