package com.example.myapp.data.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.Query
import com.example.myapp.model.File

@Dao
interface FileDao {
    @Insert
    suspend fun insert(file: File)

    @Query("SELECT * FROM file")
    suspend fun getAllFiles(): List<File>
}
