package com.example;

import javax.swing.*;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.sql.SQLException;
import java.util.List;

public class ItemListFrame extends JFrame {
    private JTable itemTable;
    private DefaultTableModel tableModel;
    private FloatingService floatingService;

    public ItemListFrame(FloatingService floatingService) {
        this.floatingService = floatingService;
        initUI();
    }

    private void initUI() {
        setTitle("Item List");
        setSize(400, 300);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);

        tableModel = new DefaultTableModel(new Object[]{"ID", "Name"}, 0);
        itemTable = new JTable(tableModel);
        JScrollPane scrollPane = new JScrollPane(itemTable);
        add(scrollPane);

        loadItems();

        JButton deleteButton = new JButton("Delete");
        deleteButton.addActionListener(new ActionListener() {
            @Override
            public void actionPerformed(ActionEvent e) {
                int selectedRow = itemTable.getSelectedRow();
                if (selectedRow != -1) {
                    try {
                        RowId rowId = (RowId) tableModel.getValueAt(selectedRow, 0);
                        floatingService.deleteItem(rowId);
                        loadItems();
                    } catch (SQLException ex) {
                        JOptionPane.showMessageDialog(ItemListFrame.this, "Error deleting item: " + ex.getMessage());
                    }
                } else {
                    JOptionPane.showMessageDialog(ItemListFrame.this, "Please select an item to delete.");
                }
            }
        });
        add(deleteButton, "South");
    }

    private void loadItems() {
        try {
            tableModel.setRowCount(0);
            List<Item> items = floatingService.getAllItems();
            for (Item item : items) {
                Object[] row = {item.getRowId(), item.getName()};
                tableModel.addRow(row);
            }
        } catch (SQLException ex) {
            JOptionPane.showMessageDialog(this, "Error loading items: " + ex.getMessage());
        }
    }

    public static void main(String[] args) {
        EventQueue.invokeLater(new Runnable() {
            @Override
            public void run() {
                try {
                    FloatingService floatingService = new FloatingService(new ItemDao());
                    ItemListFrame frame = new ItemListFrame(floatingService);
                    frame.setVisible(true);
                } catch (SQLException ex) {
                    JOptionPane.showMessageDialog(null, "Error initializing application: " + ex.getMessage());
                }
            }
        });
    }
}
