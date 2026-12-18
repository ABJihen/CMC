# -*- coding: utf-8 -*-
{
    'name': "Stock Picking Instance Generate Quotation",

    'summary': """
        Generate a quotation from a stock picking instance
        """,

    'description': """
        Generate a quotation from a stock picking instance
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','stock','sale_reporting','crm_cmc'],

    # always loaded
    'data': [
        'security/stock_picking_generate_quotation_security.xml',
        'security/ir.model.access.csv',
        'templates.xml',
        'views/stock_picking_generate_quotation.xml',
        'views/sale_reporting.xml',
        'views/sale_order_view.xml'
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}