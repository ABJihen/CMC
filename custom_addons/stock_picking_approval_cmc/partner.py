# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
from openerp.exceptions import except_orm, Warning, RedirectWarning

class res_partner(models.Model):
    _inherit = 'res.partner'
        
    @api.one
    def _cal_commercial_credit(self):
        self.commercial_credit = self.credit
        
    over_credit = fields.Boolean(string='Allow Over Credit?', required=False)
    commercial_credit = fields.Float(string='Commercial Credit', compute='_cal_commercial_credit', readonly=True, store=False)
    property_account_receivable_bill = fields.Many2one('account.account', string='Account Receivable Bill', company_dependent=True, help='This account will be used instead of the default one as the receivable bill account for the current partner')
    property_account_receivable_discount_bill = fields.Many2one('account.account', string='Account Receivable Discount Bill', company_dependent=True, help='This account will be used instead of the default one as the receivable discount bill account for the current partner')        

    @api.multi
    def action_account_bill_partner(self):
        # Create the account bill partner.	               
        code = self.property_account_receivable.code
        if '411' in code:
            code = code[3:]
            code = '4130' + code
        elif '412' in code:
            code = code[3:]
            code = '4131' + code
        else:                   
            code = '413' + code
        account_pool=self.env['account.account'].search([('code','=','4130000')])
        if account_pool:
	    for account in account_pool:
		parent_id = account.parent_id.id
		user_type = account.user_type.id
	    account_partner_id=self.env['account.account'].create({'code': code, 'name': self.name, 'parent_id': parent_id, 'type': 'other', 'user_type': user_type})	
	    self.write({'property_account_receivable_bill': account_partner_id})
	else:
	    raise except_orm(_('Warning'), _('If necessary to create the parent account 413 and the model account 4130000'))
	return True  
	   