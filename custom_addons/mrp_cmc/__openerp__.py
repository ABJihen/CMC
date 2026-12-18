# -*- coding: utf-8 -*-
{
    'name': "mrp_cmc",

    'summary': """
        module de fabrication""",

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
    'depends': ['base','mrp'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'templates.xml',
        'views/mrp_cmc.xml',
        'views/report_mrporder.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}