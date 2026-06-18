package com.example.myapp.model

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "clipboard_item")
data class ClipboardItem(
    @PrimaryKey(autoGenerate = true) val id: Long,
    val content: String,
    val type: String // e.g., "TEXT", "IMAGE"
)
