# -*- coding: utf-8 -*-

import time
from openerp import models, fields, api, _
from openerp.exceptions import except_orm, Warning, RedirectWarning
import openerp.addons.decimal_precision as dp
import logging
_logger = logging.getLogger(__name__)

'''class account_journal(models.Model):
    _inherit = 'account.journal'

    unpaid_supp_journal_id = fields.Many2one('account.journal', string="Unpaid Supplier Journal")
    discount_supp_journal_id= fields.Many2one('account.journal', string="Discount Supplier Journal")
'''

class account_voucher(models.Model):

    _inherit = "account.voucher"
    _name = "account.voucher"
  

    @api.multi
    def action_unpaid_supp_voucher(self):
        '''
        Confirm the vouchers given in ids and create the journal entries for each of them
        '''
        move_line_pool = self.env['account.move.line']
        move_pool = self.env['account.move']
        unpaid_journal=self.journal_id.unpaid_journal_id
        move_line_pairs_to_reconcile = []
        if unpaid_journal:
            for line in self.move_ids:
                if line.account_id.id == self.journal_id.default_credit_account_id.id:
                    if line.reconcile_id:
                        raise except_orm(_('Error'), _('A selected move line was already reconciled.'))
                    #Create the move
                    move = move_pool.create( move_pool.account_move_prepare(unpaid_journal.id,False,self.reference))
                    # Create the account move line.
                    move_line1=move_line_pool.create({
                            'move_id': move.id,
                            'name': unpaid_journal.name,
                            'date': move.date,
                            'ref': self.reference,
                            'partner_id': self.partner_id.id,
                            'journal_id': unpaid_journal.id,
                            'period_id': move.period_id.id,
                            'account_id': unpaid_journal.default_credit_account_id.id,
                            'company_id': line.company_id.id,
                            'debit': 0.0,
                            'credit': line.credit
                            })
                    move_line_new=move_line_pool.create({
                            'move_id': move.id,
                            'name': unpaid_journal.name,
                            'date': move.date,
                            'ref':self.reference,
                            'partner_id': self.partner_id.id,
                            'journal_id': unpaid_journal.id,
                            'period_id': move.period_id.id,
                            'account_id': line.account_id.id,
                            'company_id': line.company_id.id,
                            'debit': line.credit,
                            'credit': 0.0

                            })

                    move_line_pairs_to_reconcile.append([move_line_new.id, line.id])

            # Reconcile
            if move_line_pairs_to_reconcile:
                for pair in move_line_pairs_to_reconcile:
                    self.pool.get('account.move.line').reconcile(self._cr, self._uid, pair)
            # We payed_bill the voucher
            #self.write({'date_unpaid': move.date})
        else:
            raise except_orm(_('Error'), _('Missed journal unpaid.'))

        for move in self.move_line_ids:
            if not move.reconcile_id:
                if move.journal_id.name == 'Banque':
                    self.status_check='Paye'
                elif move.journal_id.name == 'IMPAYE CHEQUE':
                    self.status_check='ImPaye'
        return True

    

    @api.multi
    def action_unpaid_discount_supp_voucher(self):
        '''
        Confirm the vouchers given in ids and create the journal entries for each of them
        '''
        move_line_pool = self.env['account.move.line']
        move_pool = self.env['account.move']
        unpaid_journal=self.journal_id.unpaid_journal_id
        discount_journal=self.journal_id.discount_journal_id
        move_line_pairs_to_reconcile = []
        if self.reference:
            if unpaid_journal and discount_journal:
                move_escompte=self.env['account.move.line'].search([('ref','=',self.reference),('account_id','=',discount_journal.default_debit_account_id.id)])
                if len(move_escompte)==1:
                    if move_escompte.reconcile_id:
                        raise except_orm(_('Error'), _('A selected move line was already reconciled.'))
                    #Create the move
                    move = move_pool.create( move_pool.account_move_prepare(unpaid_journal.id,False,self.reference))
                    # Create the account move line.
                    move_line1=move_line_pool.create({
                            'move_id': move.id,
                            'name': unpaid_journal.name,
                            'date': move.date,
                            'ref': self.reference,
                            'partner_id': self.partner_id.id,
                            'journal_id': unpaid_journal.id,
                            'period_id': move.period_id.id,
                            'account_id': unpaid_journal.default_debit_account_id.id,
                            'company_id': move_escompte.company_id.id,
                            'debit': move_escompte.debit,
                            'credit': 0.0
                            })
                    move_line_new=move_line_pool.create({
                            'move_id': move.id,
                            'name': unpaid_journal.name,
                            'date': move.date,
                            'ref':self.reference,
                            'partner_id': self.partner_id.id,
                            'journal_id': unpaid_journal.id,
                            'period_id': move.period_id.id,
                            'account_id': move_escompte.account_id.id,
                            'company_id': move_escompte.company_id.id,
                            'debit': 0.0,
                            'credit': move_escompte.debit

                            })

                    move_line_pairs_to_reconcile.append([move_line_new.id, move_escompte.id])
                else:
                    raise except_orm(_('Error'), _('Already discounted unpaid.'))
                # Reconcile
                if move_line_pairs_to_reconcile:
                    for pair in move_line_pairs_to_reconcile:
                        self.pool.get('account.move.line').reconcile(self._cr, self._uid, pair)
                # We payed_bill the voucher
                #self.write({'date_unpaid': move.date})
            else:
                raise except_orm(_('Error'), _('Missed journal unpaid or journal discount.'))
        return True


  