# -*- coding: utf-8 -*-
{
    'name': "BLOCK/DEBLOCK C5",

    'summary': """
       """,

    'description': """
       
    """,

    'author': "KHATERCHI OLFA",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','stock_picking_approval_cmc','partner_cmc','partner_risk_insurance'],

    # always loaded
    'data': [
        'security/res_partner_security.xml',
        'security/block_classification_security.xml',
        'views/res_partner_classification.xml',
        'views/stock_picking_block_c5_view.xml',
        
        
        #'ir.model.access.csv',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
}