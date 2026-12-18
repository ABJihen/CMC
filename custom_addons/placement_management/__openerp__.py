# -*- coding: utf-8 -*-
{
    'name': 'Placement Management',
    'category': 'cmc addons',
    'version': '8.0.1.0.2',
    'license': 'AGPL-3',
    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",
    'depends': ['account','base'],
    'data': [
        'security/security_view.xml',
        'security/ir.model.access.csv',
        'views/placement_management_view.xml',
        'views/placement_management_sequence_view.xml',
        'report.xml',
        'views/placement.xml',
        'views/report_placement.xml',
      
        
    ],
    'demo': [
        
    ],
    'auto_install': False,
    'installable': True,
}
  
