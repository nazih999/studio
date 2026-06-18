package com.example.myapp.network

data class FileResponse(
    val id: String,
    val name: String,
    val size: Long,
    val parents: List<String>
)
