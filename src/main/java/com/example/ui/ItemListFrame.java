package com.example.ui;

import com.example.model.Item;
import com.example.service.FloatingService;

import javax.swing.*;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.util.List;

public class ItemListFrame extends JFrame {
    private FloatingService floatingService;
    private JTable itemTable;
    private JButton deleteButton;

    public ItemListFrame(FloatingService floatingService) {
        this.floatingService = floatingService;
        initializeUI();
    }

    private void initializeUI() {
        setTitle("Item List");
        setSize(400, 300);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);

        // Assume itemTable and deleteButton are initialized somewhere
        // For example:
        // itemTable = new JTable(itemTableModel);
        // deleteButton = new JButton("Delete");

        // Add action listener to the delete button
        deleteButton.addActionListener(new ActionListener() {
            @Override
            public void actionPerformed(ActionEvent e) {
                int selectedRow = itemTable.getSelectedRow();
                if (selectedRow != -1) {
                    Item selectedItem = (Item) itemTable.getValueAt(selectedRow, 0);
                    floatingService.deleteItem(selectedItem);
                    // Update the table model to reflect the change
                    ((DefaultTableModel) itemTable.getModel()).removeRow(selectedRow);
                } else {
                    JOptionPane.showMessageDialog(ItemListFrame.this, "Please select an item to delete.");
                }
            }
        });

        // Add components to the frame
        // For example:
        // getContentPane().add(new JScrollPane(itemTable), BorderLayout.CENTER);
        // getContentPane().add(deleteButton, BorderLayout.SOUTH);
    }

    public static void main(String[] args) {
        FloatingService floatingService = new FloatingService(new ItemDao());
        SwingUtilities.invokeLater(new Runnable() {
            @Override
            public void run() {
                new ItemListFrame(floatingService).setVisible(true);
            }
        });
    }
}
