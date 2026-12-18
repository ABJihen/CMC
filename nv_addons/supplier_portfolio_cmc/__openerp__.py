# -*- coding: utf-8 -*-
{
    'name': "supplier_portfolio_cmc",

    'summary': """Supplier Portfolio CMC""",

    'description': """
        Long description of module's purpose
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','customer_portfolio_cmc'],

    # always loaded
    'data': [
        
        'views/supplier_portfolio_cmc.xml',
        
    ],
    # only loaded in demonstration mode
    'demo': [
        
    ],
}