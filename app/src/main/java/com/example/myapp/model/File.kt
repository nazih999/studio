package com.example.myapp.model

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "file")
data class File(
    @PrimaryKey(autoGenerate = true) val id: Int,
    val name: String,
    val path: String,
    val size: Long
)
