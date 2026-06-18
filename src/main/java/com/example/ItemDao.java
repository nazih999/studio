package com.example;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

public class ItemDao {
    private Connection connection;

    public ItemDao(Connection connection) {
        this.connection = connection;
    }

    public void deleteItem(RowId rowId) throws SQLException {
        String sql = "DELETE FROM items WHERE id = ?";
        try (PreparedStatement statement = connection.prepareStatement(sql)) {
            statement.setLong(1, rowId.getId());
            statement.executeUpdate();
        }
    }

    public void deleteItem(Item item) throws SQLException {
        deleteItem(item.getRowId());
    }

    public List<Item> getAllItems() throws SQLException {
        String sql = "SELECT id, name FROM items";
        try (PreparedStatement statement = connection.prepareStatement(sql);
             ResultSet resultSet = statement.executeQuery()) {
            List<Item> items = new ArrayList<>();
            while (resultSet.next()) {
                Long id = resultSet.getLong("id");
                String name = resultSet.getString("name");
                items.add(new Item(id, name));
            }
            return items;
        }
    }
}
