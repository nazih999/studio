package com.example.clipboardhistory

import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper

class DatabaseHelper(context: Context) : SQLiteOpenHelper(context, DATABASE_NAME, null, DATABASE_VERSION) {

    companion object {
        private const val DATABASE_NAME = "ClipboardHistory.db"
        private const val DATABASE_VERSION = 1
        private const val TABLE_NAME = "clipboard_items"
        private const val COLUMN_ID = "_id"
        private const val COLUMN_ITEM = "item"
    }

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL("CREATE TABLE $TABLE_NAME ($COLUMN_ID INTEGER PRIMARY KEY AUTOINCREMENT, $COLUMN_ITEM TEXT)")
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
        db.execSQL("DROP TABLE IF EXISTS $TABLE_NAME")
        onCreate(db)
    }

    fun addItem(item: String) {
        val db = writableDatabase
        val values = ContentValues().apply {
            put(COLUMN_ITEM, item)
        }
        db.insert(TABLE_NAME, null, values)
        db.close()
    }

    fun getAllClipboardItems(): List<String> {
        val db = readableDatabase
        val cursor = db.query(TABLE_NAME, arrayOf(COLUMN_ITEM), null, null, null, null, null)
        val items = mutableListOf<String>()
        while (cursor.moveToNext()) {
            items.add(cursor.getString(cursor.getColumnIndexOrThrow(COLUMN_ITEM)))
        }
        cursor.close()
        db.close()
        return items
    }

    fun clearAllClipboardItems() {
        val db = writableDatabase
        db.delete(TABLE_NAME, null, null)
        db.close()
    }
}
