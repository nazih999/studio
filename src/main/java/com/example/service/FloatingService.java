package com.example.service;

import com.example.dao.ItemDao;
import com.example.model.Item;

public class FloatingService {
    private ItemDao itemDao;

    public FloatingService(ItemDao itemDao) {
        this.itemDao = itemDao;
    }

    // Method to delete an item from the database
    public void deleteItem(Item item) {
        itemDao.removeItem(item);
    }

    // Other methods of the class...
}
