package com.example.myapp.network

import retrofit2.Call
import retrofit2.http.GET
import retrofit2.http.Path

interface ApiService {
    @GET("files")
    fun listFiles(): Call<List<FileResponse>>

    @GET("files/{fileId}")
    fun getFile(@Path("fileId") fileId: String): Call<FileResponse>
}
