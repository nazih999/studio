package com.example;

import java.sql.RowId;

public class Item {
    private RowId rowId;
    private String name;

    public Item(RowId rowId, String name) {
        this.rowId = rowId;
        this.name = name;
    }

    public RowId getRowId() {
        return rowId;
    }

    public String getName() {
        return name;
    }
}
