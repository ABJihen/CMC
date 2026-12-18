# -*- coding: utf-8 -*-
{
    'name': "indicators",

    'summary': """
        Monthly process indicators""",

    'description': """
            Monthly process indicators: purchase, logistic, sale...    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','report','board','product','account','product_cmc','stock_inventory_line', 'accounting_reporting',
                'stock','partner_cmc','partner_risk_insurance','purchase_cmc','delivery_carrier', 'customer_reporting' , 'purchase_type','partner_sector',
                'partner_area'],

    # always loaded
    'data': [
        'security/indicators_security.xml',
        'security/ir.model.access.csv',
        'views/indicators_view.xml',
        'views/indicators_purchase_view.xml',
        'views/indicators_sale_view.xml',
        'views/indicators_logistic_view.xml',
        'views/indicators_stock_view.xml',
        'views/indicators_commercial_view.xml',
        'views/indicators_comptable.xml',

    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}