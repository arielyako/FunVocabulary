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
	"tl"	TEXT,
	FOREIGN KEY("photoID") REFERENCES "photo"("photoID"),
	PRIMARY KEY("translationID")
);
CREATE TABLE IF NOT EXISTS "vocabulary_zh" (
	"photoID"	INTEGER,
	"translationID"	INTEGER NOT NULL,
	"en_word"	TEXT,
	"tl"	TEXT,
	FOREIGN KEY("photoID") REFERENCES "photo"("photoID"),
	PRIMARY KEY("translationID")
);
CREATE TABLE IF NOT EXISTS "grammar" (
	"photoID"	INTEGER,
	"grammarID"	INTEGER NOT NULL,
	"explanation"	TEXT,
	FOREIGN KEY("photoID") REFERENCES "photo"("photoID"),
	PRIMARY KEY("grammarID")
);
CREATE TABLE IF NOT EXISTS "grammar_zh" (
	"photoID"	INTEGER,
	"grammarID"	INTEGER NOT NULL,
	"explanation"	TEXT,
	FOREIGN KEY("photoID") REFERENCES "photo"("photoID"),
	PRIMARY KEY("grammarID")
);
COMMIT;
