package com.example.myapp;

import android.os.Bundle;
import android.view.View;
import android.widget.CheckBox;
import androidx.appcompat.app.AppCompatActivity;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import java.util.ArrayList;
import java.util.Collections;

public class MainActivity extends AppCompatActivity {

    private RecyclerView recyclerView;
    private ItemAdapter adapter;
    private ArrayList<Item> items;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        recyclerView = findViewById(R.id.recyclerView);
        items = new ArrayList<>();
        // Initialize your items list here

        adapter = new ItemAdapter(items, this);
        recyclerView.setLayoutManager(new LinearLayoutManager(this));
        recyclerView.setAdapter(adapter);
    }

    public void onPinItemClick(int position) {
        if (position >= 0 && position < items.size()) {
            Item item = items.get(position);
            if (!item.isPinned()) {
                // Move the item to the top
                items.remove(position);
                items.add(0, item);

                // Update the database or data source
                updateItemInDatabase(item, true);

                adapter.notifyItemMoved(position, 0);
                adapter.notifyItemChanged(0);
            }
        }
    }

    private void updateItemInDatabase(Item item, boolean isPinned) {
        // Code to update the item's pinned status in the database
    }

    public static class ItemAdapter extends RecyclerView.Adapter<ItemAdapter.ViewHolder> {

        private ArrayList<Item> items;
        private MainActivity mainActivity;

        public ItemAdapter(ArrayList<Item> items, MainActivity mainActivity) {
            this.items = items;
            this.mainActivity = mainActivity;
        }

        @Override
        public ViewHolder onCreateViewHolder(ViewGroup parent, int viewType) {
            View view = LayoutInflater.from(parent.getContext()).inflate(R.layout.item_layout, parent, false);
            return new ViewHolder(view);
        }

        @Override
        public void onBindViewHolder(ViewHolder holder, int position) {
            Item item = items.get(position);
            holder.checkBox.setChecked(item.isPinned());
            holder.itemView.setOnClickListener(v -> mainActivity.onPinItemClick(position));
        }

        @Override
        public int getItemCount() {
            return items.size();
        }

        public static class ViewHolder extends RecyclerView.ViewHolder {
            CheckBox checkBox;

            public ViewHolder(View itemView) {
                super(itemView);
                checkBox = itemView.findViewById(R.id.checkBox);
            }
        }
    }
}
