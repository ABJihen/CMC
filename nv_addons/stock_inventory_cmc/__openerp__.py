# -*- coding: utf-8 -*-
{
    'name': "STOCK INVENTORY BARCODE",

    'description': """
      STOCK INVENTORY BARCODE
    """,
    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','stock','purchase','stock_account','declaration_cmc','product_cmc','stock_inventory_discrepancy','stock_inventory_line'],

    # always loaded
    'data': [
     #  'security/ir.model.access.csv',
        'views/stock_view.xml',

    ],
    # only loaded in demonstration mode
    'demo': [
    ],
    #'css': ['static/src/css/barcode.css']
}