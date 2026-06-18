package com.example.clipboardhistory

import android.content.ClipData
import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import androidx.fragment.app.Fragment
import androidx.recyclerview.widget.LinearLayoutManager
import androidx.recyclerview.widget.RecyclerView
import com.google.android.material.floatingactionbutton.FloatingActionButton

class ClipboardHistoryFragment : Fragment() {

    private lateinit var recyclerView: RecyclerView
    private lateinit var adapter: ClipboardAdapter
    private lateinit var dbHelper: DatabaseHelper

    override fun onCreateView(
        inflater: LayoutInflater, container: ViewGroup?,
        savedInstanceState: Bundle?
    ): View? {
        val view = inflater.inflate(R.layout.fragment_clipboard_history, container, false)

        recyclerView = view.findViewById(R.id.recyclerView)
        adapter = ClipboardAdapter()
        recyclerView.adapter = adapter
        recyclerView.layoutManager = LinearLayoutManager(context)

        dbHelper = DatabaseHelper(requireContext())

        loadClipboardHistory()

        val fab: FloatingActionButton = view.findViewById(R.id.fabClear)
        fab.setOnClickListener {
            clearClipboardHistory()
        }

        return view
    }

    private fun loadClipboardHistory() {
        val clipboardItems = dbHelper.getAllClipboardItems()
        adapter.updateData(clipboardItems)
    }

    private fun clearClipboardHistory() {
        dbHelper.clearAllClipboardItems()
        adapter.updateData(emptyList())
    }
}
