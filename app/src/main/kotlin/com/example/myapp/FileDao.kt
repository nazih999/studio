package com.example.myapp

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.Query
import androidx.room.Update

@Dao
interface FileDao {
    @Insert
    suspend fun saveClipboardHistory(history: ClipboardHistory)

    @Query("SELECT * FROM clipboard_history")
    suspend fun getClipboardHistory(): List<ClipboardHistory>
}
