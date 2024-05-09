BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS "photo" (
	"photoID"	INTEGER,
	"photoDescription_byModel"	TEXT,
	"photoDirectory"	TEXT,
	PRIMARY KEY("photoID" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "vocabulary" (
	"photoID"	INTEGER,
	"translationID"	INTEGER NOT NULL,
	"en_word"	TEXT,
	"zh_tl"	TEXT,
	"test_tl"	TEXT,
	FOREIGN KEY("photoID") REFERENCES "photo"("photoID"),
	PRIMARY KEY("translationID")
);
COMMIT;
