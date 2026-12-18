# -*- coding: utf-8 -*-
{
    'name': "Stock Inventory Product Quantity",

    'summary': """
        Stock Inventory Product Quantity
       """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','inventory_cmc'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        
        'views/stock_inventory_view.xml',
      
    ],
    # only loaded in demonstration mode
    'demo': [
       
    ],
    'css': ['static/src/css/inventory.css'],
}