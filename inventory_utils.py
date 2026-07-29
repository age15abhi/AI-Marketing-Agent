import copy
import json
import random
from datetime import datetime

import pandas as pd


def create_inventory_dataframe():
   """
   Create an initial pandas DataFrame containing sunglasses inventory.
   
   Returns:
       pd.DataFrame: A DataFrame with columns for name, item_id, description, 
                    quantity_in_stock, and price for 5 different sunglasses styles.
   """
   # Use a local Random instance for reproducible results without mutating global state
   rng = random.Random(42)
   
   # Create the sunglasses inventory data
   sunglasses_data = {
       'name': [
           'Aviator',
           'Wayfarer', 
           'Mystique',
           'Sport',
           'Round'
       ],
       'item_id': ['SG001', 'SG002', 'SG003', 'SG004', 'SG005'],
       'description': [
           'Originally designed for pilots, these teardrop-shaped lenses with thin metal frames offer timeless appeal. The large lenses provide excellent coverage while the lightweight construction ensures comfort during long wear.',
           'Featuring thick, angular frames that make a statement, these sunglasses combine retro charm with modern edge. The rectangular lenses and sturdy acetate construction create a confident look.',
           'Inspired by 1950s glamour, these frames sweep upward at the outer corners to create an elegant, feminine silhouette. The subtle curves and often embellished temples add sophistication to any outfit.',
           'Designed for active lifestyles, these wraparound sunglasses feature a single curved lens that provides maximum coverage and wind protection. The lightweight, flexible frames include rubber grips.',
           'Circular lenses set in minimalist frames create a thoughtful, artistic appearance. These sunglasses evoke a scholarly or creative vibe while remaining effortlessly stylish.'
       ],
       'quantity_in_stock': [
           rng.randint(3, 25) for _ in range(5)
       ],
       'price': [
           rng.randint(75, 150) for _ in range(5)
       ]
   }
   
   # Create and return the DataFrame
   return pd.DataFrame(sunglasses_data)

from datetime import datetime

import pandas as pd


def create_transaction_dataframe(opening_balance=500.00):
    """
    Create an initial pandas DataFrame for tracking store transactions.
    
    Args:
        opening_balance (float): Starting cash register balance for the day. Defaults to $500.00.
    
    Returns:
        pd.DataFrame: A DataFrame with columns for transaction_id, customer_name, 
                     transaction_summary, transaction_amount, and balance_after_transaction.
                     Includes an initial transaction representing the opening register balance.
    """
    
    # Create the opening balance transaction
    opening_transaction = {
        'transaction_id': ['TXN001'],
        'customer_name': ['OPENING_BALANCE'],
        'transaction_summary': ['Daily opening register balance'],
        'transaction_amount': [opening_balance],
        'balance_after_transaction': [opening_balance]
    }
    
    # Create and return the DataFrame
    return pd.DataFrame(opening_transaction)


# Example usage:
if __name__ == "__main__":
    # Initialize the transaction tracker
    transaction_df = create_transaction_dataframe()
    print("Transaction DataFrame initialized:")
    print(transaction_df)
    print(f"\nCurrent register balance: ${transaction_df['balance_after_transaction'].iloc[-1]:.2f}")

def create_ledger_dataframe():
   """
   Create an empty pandas DataFrame to serve as a sales ledger.
   
   Returns:
       pd.DataFrame: Empty DataFrame with columns for transaction_date, 
                    item_id, quantity, and transaction_type
   """
   return pd.DataFrame(columns=['transaction_date', 'item_id', 'quantity', 'transaction_type'])


def get_formatted_item_names(df):
   """
   List all item names in the inventory database.
   
   This function can be used to find the best matching item name to a natural language description.
   The names returned by this function can be used with other inventory tools like check_stock_by_name() 
   and update_stock().
   
   Args:
       df (pd.DataFrame): The inventory DataFrame
   
   Returns:
       list: A list of all item names in the inventory
   """
   return df['name'].tolist()


def check_inventory_by_name(df, item_name):
   """
   Check if an item is in stock by searching for it by name.
   
   Args:
       df (pd.DataFrame): The inventory DataFrame
       item_name (str): The name of the item to check (case-insensitive)
   
   Returns:
       int: The quantity in stock, or -1 if item not found
   """
   # Convert search term to lowercase for case-insensitive matching
   item_name_lower = item_name.lower()
   
   # Find the item (case-insensitive search)
   matching_items = df[df['name'].str.lower() == item_name_lower]
   
   if matching_items.empty:
       return -1
   
   # Get the quantity from the first matching item
   return matching_items.iloc[0]['quantity_in_stock']

def update_stock(df, item_name, transaction_type, quantity):
   """
   Update the stock quantity for an item based on a transaction.
   
   Args:
       df (pd.DataFrame): The inventory DataFrame
       item_name (str): The name of the item to update (case-insensitive)
       transaction_type (str): Either 'sale' or 'return'
       quantity (int): The quantity to add or subtract (must be > 0)
   
   Returns:
       bool: True if update was successful, False if item not found or invalid input
   """
   # Validate inputs
   if quantity <= 0:
       return False
   
   if transaction_type.lower() not in ['sale', 'return']:
       return False
   
   # Convert search term to lowercase for case-insensitive matching
   item_name_lower = item_name.lower()
   
   # Find the item
   item_mask = df['name'].str.lower() == item_name_lower
   
   if not item_mask.any():
       return False
   
   # Update the quantity based on transaction type
   if transaction_type.lower() == 'sale':
       df.loc[item_mask, 'quantity_in_stock'] -= quantity
   elif transaction_type.lower() == 'return':
       df.loc[item_mask, 'quantity_in_stock'] += quantity
   
   # Ensure quantity doesn't go below 0
   df.loc[item_mask, 'quantity_in_stock'] = df.loc[item_mask, 'quantity_in_stock'].clip(lower=0)
   
   return True





