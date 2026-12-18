# -*- coding: utf-8 -*-
{
    'name': "Aged Open Invoices Report XLS",

    'summary': """
        Export aged open invoices report on XLS
        """,

    'description': """
        This module adds XLS export to the aged open invoices report
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['report_xls', 'account_financial_report_webkit'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'wizard/aged_open_invoices_wizard.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}