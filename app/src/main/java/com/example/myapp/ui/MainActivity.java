package com.example.myapp.ui;

import android.os.Bundle;
import androidx.appcompat.app.AppCompatActivity;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import java.util.List;

public class MainActivity extends AppCompatActivity {

    private RecyclerView recyclerView;
    private ItemAdapter itemAdapter;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        recyclerView = findViewById(R.id.recyclerView);
        recyclerView.setLayoutManager(new LinearLayoutManager(this));

        // Load items from database
        ItemDatabase db = ItemDatabase.getDbInstance(this);
        List<Item> items = db.itemDao().getAllItems();
        itemAdapter = new ItemAdapter(items, this::onItemDeleteClick);
        recyclerView.setAdapter(itemAdapter);
    }

    private void onItemDeleteClick(Item item) {
        itemAdapter.onItemDeleteClick(item);
    }
}
