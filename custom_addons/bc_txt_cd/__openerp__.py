# -*- coding: utf-8 -*-
{
    'name': "bc_txt_cd",

    'summary': """
        signed voucher to generate CD""",

    'description': """
        generate a CD for the quarter
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','purchase'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'data/bc_txt_cd_sequence.xml',
        'views/bc_txt_cd_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}