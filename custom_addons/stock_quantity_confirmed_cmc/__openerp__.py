# -*- coding: utf-8 -*-
{
    'name': "stock_quantity_confirmed_cmc",

    'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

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
    'depends': ['base','stock','stock_account','stock_cmc'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'security/stock_quantity_security.xml',
        'templates.xml',
        'views/stock_confirmer_details_cmc_view.xml',
        'views/stock_quantity_confirmed_cmc_view.xml',
        'data/parameter_data.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}