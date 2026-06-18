package com.example;

import java.sql.SQLException;
import java.util.List;

public class FloatingService {
    private ItemDao itemDao;

    public FloatingService(ItemDao itemDao) {
        this.itemDao = itemDao;
    }

    public void deleteItem(RowId rowId) throws SQLException {
        itemDao.deleteItem(rowId);
    }

    public void deleteItem(Item item) throws SQLException {
        itemDao.deleteItem(item);
    }

    public List<Item> getAllItems() throws SQLException {
        return itemDao.getAllItems();
    }
}
