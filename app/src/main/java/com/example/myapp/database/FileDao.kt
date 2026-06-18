package com.example.myapp.database

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.Query
import com.example.myapp.model.ClipboardItem

@Dao
interface FileDao {

    @Insert
    fun insert(item: ClipboardItem): Long

    @Query("SELECT * FROM clipboard_item")
    fun getAll(): LiveData<List<ClipboardItem>>
}
