# -*- coding: utf-8 -*-
{
    'name': 'Accounting Third',
    'category': 'cmc addons',
    'version': '8.0.1.0.2',
    'license': 'AGPL-3',
    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",
    'depends': ['account','base'],
    'data': [
        'security/security_view.xml',
        'security/ir.model.access.csv',
        'views/accounting_third_view.xml',
        'views/accounting_third_sequence.xml',
        'views/layout.xml',
        'views/report_slipsent.xml',
        'report.xml',
        'views/report_slipapproved.xml',
        'views/slipapproved.xml',
        'views/outstandingsupplier.xml',
        'views/report_outstandingsupplier.xml',        
        
    ],
    'demo': [
        
    ],
    'auto_install': False,
    'installable': True,
}
 
