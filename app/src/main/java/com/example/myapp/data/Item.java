package com.example.myapp.data;

import androidx.room.Entity;
import androidx.room.PrimaryKey;

@Entity(tableName = "item")
public class Item {

    @PrimaryKey(autoGenerate = true)
    public int id;

    public String name;

    public Item(String name) {
        this.name = name;
    }
}
