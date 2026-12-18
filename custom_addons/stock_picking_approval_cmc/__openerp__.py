# -*- coding: utf-8 -*-
{
    'name': "stock_picking_approval_cmc",

    'summary': """
        Stock Picking Approval CMC""",

    'description': """
        Long description of module's purpose
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','stock'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'security/stock_picking_approval_cmc_security.xml',
        'templates.xml',
        'views/stock.xml',
        'views/partner.xml',

    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}