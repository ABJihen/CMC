# -*- coding: utf-8 -*-
{
    'name': "Report Qweb Invoice Template B",

    'summary': """Report Invoice Template B
        """,

    'description': """
        
    """,

    'author': "Christine Confection",
    'website': "http://www.yourcompany.com",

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
        'views/layout.xml',
        'views/report_accountinvoice.xml',
        'views/report_accountinvoicesdirecte.xml',
        'views/report_accountinvoicessimple.xml',
        'views/report_accountmailinvoice.xml',
        'views/report_accountmailrefund.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
} 
 
