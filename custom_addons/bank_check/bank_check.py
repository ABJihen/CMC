# -*- coding: utf-8 -*-

from openerp import models, fields, api,_

class bank_check(models.Model):
    _name = 'bank.check'
    _description = "Bank Check"

    reference = fields.Char('Bank check Number',readonly=True)
    ccb_number = fields.Many2one('res.partner.bank', required=True,String="N° CCB")
    check_demand_date = fields.Date(String="Demand check date")
    check_receipt_date = fields.Date(String="Demand check date")
    check_start_number = fields.Integer(String="Check start number")
    check_end_number = fields.Integer(String="Check start number")
    check_get_date = fields.Date(String="Get check date")
    check_send_date = fields.Date(String="Send check date")

    @api.model
    def create(self, vals):
        vals['reference'] = self.env['ir.sequence'].get('bank.check.seq')
        return super(bank_check, self).create(vals)

    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if not len(ids):
            return []
        def _name_get(d):
            reference = d.get('reference','')
            if reference:
                reference = '%s' % (reference)
            return (d['id'], reference)

        result = []
        for check in self.browse(cr, user, ids, context=context):
            mydict = {
		'id': check.id,
		'reference': check.reference,
		}
	    result.append(_name_get(mydict))
        return result

class bank_check_transmit(models.Model):
    _name = 'bank.check.transmit'
    _description = "Check Transmit"


    ccb_number = fields.Many2one('res.partner.bank', required=True,String="N° CCB")
    check_date = fields.Date(String="Check date")
    beneficiary_name = fields.Char(String="Beneficiary name")

    check_number = fields.Integer(String="Check number")
    state = fields.Selection(
            [('draft','Draft'),
             ('cancel','Cancelled'),
             ('paid','Paid'),
             ('reject','Reject')
            ], 'Status',default='draft', readonly=True, track_visibility='onchange', copy=False,
            help=' * The \'Draft\' status is used when a user is encoding a new and unconfirmed check. \
                        \n* The \'Reject\' when voucher is in reject status, \
                        \n* The \'Paid\' status is used when user create check,and the check is paid \
                        \n* The \'Cancelled\' status is used when user cancel check.')
    journal_id= fields.Many2one('account.journal', related='ccb_number.journal_id', store=False,String="Journal")
    currency_id= fields.Many2one('res.currency', related='journal_id.currency',readonly=True, store=False,String="Currency")
    partner_id =  fields.Many2one('res.partner', required=True,String="Partner")
    check_amount = fields.Float(String="Amount")
    bank_check_number = fields.Many2one('bank.check', required=True,String="Bank Check number")
    type = fields.Selection([
            ('supplier','Supplier'),
            ('custumer','Customer'),
            ('employee','Employee'),
            ('cash','Cash'),
        ],'Type', readonly=True, states={'draft':[('readonly',False)]})

    def name_get(self, cr, user, ids, context=None):
        name=''
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if not len(ids):
            return []
        def _name_get(d):
            check_number = d.get('check_number','')
            if check_number:
                check_number = '%s' % (check_number)
            return (d['id'], check_number)

        result = []
        for chech in self.browse(cr, user, ids, context=context):
            mydict = {
            'id': chech.id,
            'check_number': chech.check_number,
            }
            result.append(_name_get(mydict))
        return result

    @api.multi
    def action_check_paid(self):
        # go from draft state to paid state
        self.write({'state': 'paid'})
        return True
    @api.multi
    def action_check_reject(self):
        # go from draft state to reject state
        self.write({'state': 'reject'})
        return True
    @api.multi
    def action_check_cancel(self):
        # go from draft state to cancel state
        self.write({'state': 'cancel'})
        return True