package com.example.myapp.data;

import androidx.room.Dao;
import androidx.room.Delete;
import androidx.room.Insert;
import androidx.room.Query;
import java.util.List;

@Dao
public interface ItemDao {

    @Query("SELECT * FROM item")
    List<Item> getAllItems();

    @Insert
    void insert(Item item);

    @Delete
    void delete(Item item);
}
