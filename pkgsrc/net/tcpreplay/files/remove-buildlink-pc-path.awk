# Remove one exact configure-time buildlink search path from static metadata.
BEGIN {
	exact = "-L" buildlink_dir "/lib"
}

$1 == "Libs.private:" {
	printf "%s", $1
	for (i = 2; i <= NF; i++) {
		if ($i != exact)
			printf " %s", $i
	}
	printf "\n"
	next
}

{ print }
