# -*- coding: utf-8 -*-
{
    'name': "account_invoice_tree_update",

    'summary': """
       
        """,

    'description': """
        ajout des champs dans la facture client
        

    """,

    'author': "Olfa Khaterchi",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','account_invoice_cmc','sale_declaration'],

    # always loaded
    'data': [
        
        'account_invoice_tree_update.xml',
        
    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}