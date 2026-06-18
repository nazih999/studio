package com.example.myapp

import android.content.Context
import androidx.lifecycle.LiveData
import com.example.myapp.database.ClipboardDatabase
import com.example.myapp.model.ClipboardItem
import javax.inject.Inject

class ClipboardManager @Inject constructor(private val context: Context) {

    private val clipboardDatabase: ClipboardDatabase = ClipboardDatabase.getDatabase(context)

    fun saveClipboardItem(item: ClipboardItem): Boolean {
        return try {
            clipboardDatabase.clipboardDao().insert(item)
            true
        } catch (e: Exception) {
            false
        }
    }

    fun getClipboardHistory(): LiveData<List<ClipboardItem>> {
        return clipboardDatabase.clipboardDao().getAll()
    }
}
