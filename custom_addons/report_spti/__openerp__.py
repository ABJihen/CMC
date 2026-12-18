# -*- coding: utf-8 -*-
{
    'name': "Report SPTI",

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
    'depends': ['account','report','amount_to_text_fr'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'report.xml',
        'views/report_accountinvoice.xml',
        'views/layout.xml',
        'views/report_bla.xml',
        'views/report_accountinvoicesdirecte.xml',
        'views/report_accountinvoicessimple.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
} 
