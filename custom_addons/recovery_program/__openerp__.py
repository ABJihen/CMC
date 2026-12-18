# -*- coding: utf-8 -*-
{
    'name': "Recovery Program",

    'summary': """
        create recovery program
        select picking
        print recovery program""",

    'description': """
        Create and print recovery program
    """,


    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account_payment'],

    # always loaded
    'data': [
        'security/recovery_program_security.xml',
        'security/ir.model.access.csv',
        'views/recovery_program_sequence.xml',
        'views/recovery_program_view.xml',
        'views/report.xml',
        'views/report_recovery_program.xml'
    ],
    # only loaded in demonstration mode

}