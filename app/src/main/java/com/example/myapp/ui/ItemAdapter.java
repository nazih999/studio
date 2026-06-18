package com.example.myapp.ui;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;
import java.util.List;

public class ItemAdapter extends RecyclerView.Adapter<ItemAdapter.ViewHolder> {

    private List<Item> items;
    private OnItemDeleteListener onItemDeleteListener;

    public interface OnItemDeleteListener {
        void onDeleteItemClick(Item item);
    }

    public ItemAdapter(List<Item> items, OnItemDeleteListener onItemDeleteListener) {
        this.items = items;
        this.onItemDeleteListener = onItemDeleteListener;
    }

    @NonNull
    @Override
    public ViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        View view = LayoutInflater.from(parent.getContext()).inflate(R.layout.item_layout, parent, false);
        return new ViewHolder(view);
    }

    @Override
    public void onBindViewHolder(@NonNull ViewHolder holder, int position) {
        Item item = items.get(position);
        holder.textView.setText(item.getName());
        holder.deleteButton.setOnClickListener(v -> onItemDeleteListener.onDeleteItemClick(item));
    }

    @Override
    public int getItemCount() {
        return items.size();
    }

    public static class ViewHolder extends RecyclerView.ViewHolder {
        TextView textView;
        Button deleteButton;

        public ViewHolder(View itemView) {
            super(itemView);
            textView = itemView.findViewById(R.id.textView);
            deleteButton = itemView.findViewById(R.id.deleteButton);
        }
    }

    public void onItemDeleteClick(Item item) {
        // Step 2: Implement the logic for deleting an item from the database
        ItemDatabase db = ItemDatabase.getDbInstance(itemView.getContext());
        db.itemDao().delete(item);

        // Step 3: Update the UI to reflect the change by removing the deleted item from the RecyclerView and notifying the adapter of the change
        int position = items.indexOf(item);
        if (position != -1) {
            items.remove(position);
            notifyItemRemoved(position);
        }
    }
}
