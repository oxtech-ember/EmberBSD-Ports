/* SPDX-License-Identifier: BSD-2-Clause */
/* Run in an empty, writable directory. */
#include <sqlite3.h>
#include <sqlite3recover.h>
#include <stdio.h>
#include <stdlib.h>

#define CHECK(expr) do { \
	if (!(expr)) { \
		fprintf(stderr, "failed at line %d: %s\n", __LINE__, #expr); \
		return EXIT_FAILURE; \
	} \
} while (0)

int
main(void)
{
	sqlite3 *db;
	sqlite3_recover *recovery;
	sqlite3_stmt *stmt;

	CHECK(sqlite3_open("input.db", &db) == SQLITE_OK);
	CHECK(sqlite3_exec(db, "CREATE TABLE drawing (id INTEGER PRIMARY KEY,"
	    " layer TEXT); INSERT INTO drawing VALUES (7, 'ink')",
	    NULL, NULL, NULL) == SQLITE_OK);
	recovery = sqlite3_recover_init(db, "main", "restored.db");
	CHECK(recovery != NULL);
	CHECK(sqlite3_recover_run(recovery) == SQLITE_OK);
	CHECK(sqlite3_recover_finish(recovery) == SQLITE_OK);
	CHECK(sqlite3_close(db) == SQLITE_OK);

	CHECK(sqlite3_open_v2("restored.db", &db, SQLITE_OPEN_READONLY,
	    NULL) == SQLITE_OK);
	CHECK(sqlite3_prepare_v2(db, "SELECT id FROM drawing WHERE layer='ink'",
	    -1, &stmt, NULL) == SQLITE_OK);
	CHECK(sqlite3_step(stmt) == SQLITE_ROW);
	CHECK(sqlite3_column_int(stmt, 0) == 7);
	CHECK(sqlite3_step(stmt) == SQLITE_DONE);
	CHECK(sqlite3_finalize(stmt) == SQLITE_OK);
	CHECK(sqlite3_close(db) == SQLITE_OK);
	return EXIT_SUCCESS;
}
