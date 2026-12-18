# coding=utf-8
from openerp import api, tools, SUPERUSER_ID,models

from openerp.exceptions import except_orm, Warning, RedirectWarning
from openerp import models,fields, api, exceptions, _
from openerp.osv import expression,osv
import logging
_log = logging.getLogger(__name__)
import openerp
import openerp.addons.decimal_precision as dp
from openerp import netsvc
import time




class sale_order(models.Model):
    _inherit = "sale.order"
    
    
    min_autoriser = fields.Boolean('allow min margin',track_visibility='onchange')

    
    #old api
    def action_button_min_autoriser(self, cr, uid, ids, context=None):
        message=""
        sale_order=self.pool.get('sale.order').browse(cr, uid, ids[0])
        if sale_order:
            self.write(cr, uid, ids, {'min_autoriser': 'True'})
        if sale_order.partner_id.customer == False:
            raise except_orm(_('Warning!'),_('This partner is not a customer'))     
        assert len(ids) == 1, 'This option should only be used for a single id at a time.'
        self.signal_workflow(cr, uid, ids, 'order_confirm')
        return True   
    
    #old api
    def action_button_autoriser(self, cr, uid, ids, context=None):
        message=""
        message_margin=""
        message_cost_price=""
        
        parameter_obj = self.pool.get('ir.config_parameter')
        
        margin_seuil = float(parameter_obj.get_param(cr, uid, 'margin_seuil'))
        margin_min_seuil = float(parameter_obj.get_param(cr, uid, 'margin_min_seuil'))
        
        srv = parameter_obj.get_param(cr, uid, 'partner_name')
        partners = srv.split(',')
        
        sale_order=self.pool.get('sale.order').browse(cr, uid, ids[0])
        
        if sale_order:
            for line in sale_order.order_line:
                    sale_margin =0.0
                    if line.product_id:
                        if (line.company_id):
                            company=line.company_id
                            if(company):
                                from_currency_id=company.sale_price_currency_id
                                to_currency_id=company.currency_id
                                from_amount= line.price_unit
                                date_ctx = {'date': time.strftime('%Y-%m-%d')}
                                prix_converti=from_currency_id.compute_sale_conversion(from_amount,to_currency_id)
                                
                                if line.product_id.purchase_cost_price==0:
                                    message_cost_price=message_cost_price+ '(' + line.product_id.default_code +'); \n'
                                             
                                if line.product_id.purchase_cost_price!=0:
                                    sale_margin = prix_converti-line.product_id.purchase_cost_price
                                    marge= ((prix_converti/line.product_id.purchase_cost_price)-1)*100
                                    #_log.exception("prix_converti: %s", prix_converti)
                                    #_log.exception("purchase_cost_price: %s", line.product_id.purchase_cost_price)
                                    #_log.exception("sale_margin: %s", sale_margin)
                                    #_log.exception("PRODUCT: %s", line.product_id.default_code)
                                    #_log.exception("MARGE: %s", marge)
                                    #_log.exception("SEUIL: %s", margin_min_seuil)                                    
                                    if marge<margin_min_seuil and sale_order.partner_id.name not in partners :
                                        message_margin=message_margin + line.product_id.default_code +'. \n'
                                       
                   
                   
        if message_margin !="":  
            message_margin=_('the marge of the product is inferior to minimal margin (<'+ str(margin_min_seuil)+'%): ' )+ '\n'+ message_margin
            raise except_orm(_(' '), _(message_margin))
        
        self.write(cr, uid, ids, {'autoriser': 'True'})
        if sale_order.partner_id.customer == False:
            raise except_orm(_('Warning!'),_('This partner is not a customer'))     
        assert len(ids) == 1, 'This option should only be used for a single id at a time.'
        self.signal_workflow(cr, uid, ids, 'order_confirm')
        return True        
    
    
    #old api
    def action_button_confirm(self, cr, uid, ids, context=None):
        message_margin=""
        message_cost_price=""
        message_product=""
        msg_instance=""
        list_inst=""
        sale_order=self.pool.get('sale.order').browse(cr, uid, ids[0])

        parameter_obj = self.pool.get('ir.config_parameter')
        param_required_office_order_number = parameter_obj.get_param(cr, uid, 'required_office_order_number')
        margin_seuil = float(parameter_obj.get_param(cr, uid, 'margin_seuil'))
        srv = parameter_obj.get_param(cr, uid, 'partner_name')
        partners = srv.split(',')
        if param_required_office_order_number == 'True' and not sale_order.office_order_number:
            raise except_orm(_('Warning!'), _('Office order number is required.'))

        if sale_order.partner_id.customer == False:
            raise except_orm(_('Warning!'),_('This partner is not a customer'))     
        for line in sale_order.order_line.sorted(key=lambda r: r.create_date):
            if not line.product_id:
                if line.price_unit >= 0.001:
                    message_product = message_product + '(The price of this item ' +line.name+ ' should not be entered); \n'
        if message_product != "":
            raise except_orm(_('Warning!'), _(message_product))

        parameter_obj = self.pool.get('ir.config_parameter')
        param_test_marge = parameter_obj.get_param(cr, uid, 'test.marge.negative')
        param_test_cost = parameter_obj.get_param(cr, uid, 'test.cost.price.zero')

        if param_test_marge =="True":
            for line in sale_order.order_line:
                sale_margin =0.0
                if line.product_id:
                    if (line.company_id):
                        company=line.company_id
                        if(company):
                            from_currency_id=company.sale_price_currency_id
                            to_currency_id=company.currency_id
                            from_amount= line.price_unit
                            date_ctx = {'date': time.strftime('%Y-%m-%d')}
                            prix_converti=from_currency_id.compute_sale_conversion(from_amount,to_currency_id)
                            #if param_test_cost=="True":
                                #if(line.product_id.purchase_cost_price==0):
                                    #message_cost_price=message_cost_price+ '(' + line.product_id.default_code +'); \n'
                                    #_log.info("True: %s", message_cost_price)
                            if line.product_id.purchase_cost_price==0:
                                message_cost_price=message_cost_price+ '(' + line.product_id.default_code +'); \n'
                                       
                            if line.product_id.purchase_cost_price!=0:
                                sale_margin = prix_converti-line.product_id.purchase_cost_price
                                marge= ((prix_converti/line.product_id.purchase_cost_price)-1)*100
                                
                                if (marge<=margin_seuil and sale_order.partner_id.name not in partners) or marge < 0:
                                    message_margin=message_margin + line.product_id.default_code +'. \n'
                    instance= self.pool.get('stock.move').search(cr,uid,[('product_id','=',line.product_id.id),
                                                                             ('picking_id.partner_id','=',sale_order.partner_id.id),
                                                                             ('state','not in',('done','cancel')),
                                                                             ('picking_id.name','ilike','Instance'),
                                                                             ('picking_id.picking_type_code','=','outgoing')], context=context)
                    instance_obj=self.pool.get('stock.move').browse(cr,uid,instance,context)
                    for inst in instance_obj:
                        list_inst=list_inst+ '('+inst.picking_id.name+')'
                    if instance:
                        msg_instance= msg_instance + _('Product: ') + str(line.product_id.default_code)+' ' + _('exist in Instance N: ')+ list_inst

        if msg_instance!="":
            self.write(cr, uid, ids, {'nbr_alert_instance': self.pool.get('sale.order').browse(cr, uid, ids[0]).nbr_alert_instance + 1})
            cr.commit()
            if self.pool.get('sale.order').browse(cr, uid, ids[0]).nbr_alert_instance < 4 :
                title = _('Erreur Instance')
                raise exceptions.Warning(title, msg_instance)

        if sale_order.partner_id.customer == False:
            raise osv.except_osv(_('Warning!'),_('This partner is not a customer'))
        if message_cost_price == "" and message_margin =="" : 
            assert len(ids) == 1, 'This option should only be used for a single id at a time.'
            self.signal_workflow(cr, uid, ids, 'order_confirm')
            return True
        if message_cost_price != "":
            message_cost_price=_(' the purhase_cost_price is 0: ' )+ '\n'+ message_cost_price
            raise except_orm(_(' '), _(message_cost_price))
        elif message_margin !="":  
            message_margin=_('the marge of the product is negative (<='+ str(margin_seuil)+'%): ' )+ '\n'+ message_margin
            raise except_orm(_(' '), _(message_margin))


class sale_order_line(models.Model):
    _inherit = "sale.order.line"
    
    @api.one
    def get_margin(self):
        #_logger.info('self: %s', self.product_id)
        #_logger.info('self: %s', self.company_id)
        marge=0
        if self.product_id:
            if (self.company_id):
                company=self.company_id
                if(company):
                    from_currency_id=company.sale_price_currency_id
                    to_currency_id=company.currency_id
                    from_amount= self.price_unit
                    date_ctx = {'date': time.strftime('%Y-%m-%d')}
                    prix_converti=from_currency_id.compute_sale_conversion(from_amount,to_currency_id)
                                 
                    if self.product_id.purchase_cost_price!=0:
                        sale_margin = prix_converti-self.product_id.purchase_cost_price
                        marge= ((prix_converti/self.product_id.purchase_cost_price)-1)*100
                        #_logger.info('MARGE: %s', marge)
        self.margin_pr=marge
        
    margin_pr = fields.Float('Marge %', compute='get_margin')
       
                 
 