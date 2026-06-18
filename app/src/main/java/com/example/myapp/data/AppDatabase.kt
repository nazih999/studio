package com.example.myapp.data

import androidx.room.Database
import androidx.room.RoomDatabase
import com.example.myapp.data.dao.FileDao
import com.example.myapp.model.File

@Database(entities = [File::class], version = 1)
abstract class AppDatabase : RoomDatabase() {
    abstract fun fileDao(): FileDao
}
