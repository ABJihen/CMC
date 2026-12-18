# -*- coding: utf-8 -*-
{
    'name': "salesman_cmc",

    'summary': """ Salesman CMC""",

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
    'depends': ["base","product",],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'templates.xml',
        'views/salesman_cmc.xml'
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}