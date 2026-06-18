package com.example.myapp;

public class Item {
    private String name;
    private boolean isPinned;

    public Item(String name) {
        this.name = name;
        this.isPinned = false;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public boolean isPinned() {
        return isPinned;
    }

    public void setPinned(boolean pinned) {
        isPinned = pinned;
    }
}
