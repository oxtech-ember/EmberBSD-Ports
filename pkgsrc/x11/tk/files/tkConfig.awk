# Rewrite generated Tk config paths with literal string matching.
function replace_once(text, old, new, pos) {
	pos = index(text, old)
	if (pos == 0)
		return text
	return substr(text, 1, pos - 1) new substr(text, pos + length(old))
}

function boundary(c) {
	return c == "" || c ~ /^[[:space:]]$/ || c == "\"" || c == "'"
}

function replace_lib_path(text, old, new, start, pos, before, after) {
	start = 1
	while (start <= length(text)) {
		pos = index(substr(text, start), old)
		if (pos == 0)
			break
		pos += start - 1
		before = (pos == 1 ? "" : substr(text, pos - 1, 1))
		after = substr(text, pos + length(old), 1)
		if (boundary(before) && boundary(after)) {
			text = substr(text, 1, pos - 1) new substr(text, pos + length(old))
			start = pos + length(new)
		} else {
			start = pos + 1
		}
	}
	return text
}

BEGIN {
	source = ENVIRON["TK_CONFIG_SOURCE_DIR"]
	prefix = ENVIRON["TK_CONFIG_PREFIX"]
	cross = ENVIRON["TK_CONFIG_CROSS_DESTDIR"]
	source_lib = source "/unix"
	target_lib = prefix "/lib"
	target_include = prefix "/include/tk"
	old_lib = "-L" cross prefix "/lib"
	new_lib = "-L" target_lib
}

{
	line = replace_once($0, source_lib, target_lib)
	line = replace_once(line, source, target_include)
	if (cross != "" && line ~ /^TK_LIBS=/)
		line = replace_lib_path(line, old_lib, new_lib)
	print line
}
