# -*- coding: utf-8 -*-
{
    'name': "Report Qweb Purchase CMC",

    'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

    'description': """
        Long description of module's purpose
    """,

    'author': "Christine Confection",
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['purchase_cmc','report', 'account'],

    # always loaded
    'data': [
        'security/report_purchase_security.xml',
        'report.xml',
        'views/report_ficheecartcmc.xml',
        'views/report_ecartordercmc.xml',
        'views/report_instancecmc.xml',
        'views/account_invoice_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
} 
