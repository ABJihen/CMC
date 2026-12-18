# -*- coding: utf-8 -*-
import xmlrpclib
import ssl
from openerp import models, fields, api
from openerp.tools.translate import _
from openerp.addons.base.res.res_partner import format_address
from openerp.osv import osv
from datetime import date, timedelta, datetime

#
# class daily_report(models.Model):
#     _name = "daily.report"
#     _inherit = ['mail.thread']
#
#     name = fields.Char(string='Number')
#     date = fields.Datetime(string='Date', help='Date visit.')
#     locality = fields.Char(string='Locality')
#     partner_id = fields.Many2one('res.partner', string='Partner')
#     observation = fields.Text(string='Observation')
#     user_id = fields.Many2one('res.users', string='Salesman')
#     reason_visit = fields.Selection(selection=[('regular_visit', 'Regular Visit'),('recovery', 'Recovery'),('negotiation', 'Negotiation'),('other', 'Other')])
#     other_reason_visit = fields.Char(string='Other Reason Visit')
#     state = fields.Selection(selection=[('draft', 'Draft'),('confirmed', 'Confirmed'),('cancel', 'Cancel')], default='draft', track_visibility='onchange')
#
#     @api.model
#     def create(self, vals):
#         vals['name'] = self.env['ir.sequence'].get('daily.report')
#         return super(daily_report, self).create(vals)
#
#     @api.multi
#     def action_confirmed(self):
#         """ Changes state to confirmed.
#         @return: True
#         """
#         self.write({'state': 'confirmed'})
#         return True


class crm_lead(format_address, models.Model):
    """ CRM Lead Case """
    _inherit = "crm.lead"

    src_db_name= fields.Char(string='SRC db name')
    src_quotation_id= fields.Integer(string='SRC quotation id')
    src_email_answer= fields.Char(string='SRC email answer')
    reason_of_lost = fields.Selection(selection=[('price', 'Price'),('delivery_time', 'Delivery time'),('other', 'Other')],track_visibility='onchange')
    description = fields.Text('Internal Notes')
    note = fields.Text('Notes', track_visibility='onchange')


    @api.multi
    def _send_request(self,lead,message):

        #sync request for the quotation
        target_servers = self.env['purchase.synchronization.target.server'].search_read([('name','=',lead.src_db_name)])
        if not target_servers:
            raise osv.except_osv(_('Target server not found!'),_('Target server not configured %s.'))

        host_target = target_servers[0]['host']
        port_target = int(target_servers[0]['port'])
        db_target = target_servers[0]['db_name']
        username_target = target_servers[0]['user']
        password_target = target_servers[0]['password']

        try:
            if(port_target):
                url1_target = '%s:%d/xmlrpc/2/common'%(host_target,port_target)
                url2_target = '%s:%d/xmlrpc/2/object'%(host_target,port_target)
            else:
                url1_target = '%s/xmlrpc/2/common'%(host_target)
                url2_target = '%s/xmlrpc/2/object'%(host_target)
            if('https' in host_target):
                ssl.PROTOCOL_SSLv23 = ssl.PROTOCOL_TLSv1
                common_target = xmlrpclib.ServerProxy(url1_target, verbose=False, use_datetime=False, context=ssl._create_unverified_context())
                uid_target = common_target.authenticate(db_target, username_target, password_target, {})
                target_connection = xmlrpclib.ServerProxy(url2_target, verbose=False, use_datetime=False, context=ssl._create_unverified_context())
            else:
                common_target = xmlrpclib.ServerProxy(url1_target, verbose=False, use_datetime=False)
                uid_target = common_target.authenticate(db_target, username_target, password_target, {})
                target_connection = xmlrpclib.ServerProxy(url2_target, verbose=False, use_datetime=False)
        except Exception, e:
            raise Warning( _("Unable to Connect to Database. 'Error: %s'") % e)

        # get the quotation in src db
        try:
            src_quotation = target_connection.execute_kw(db_target, uid_target, password_target, 'sale.order', 'search_read', [[['id', '=', lead.src_quotation_id]]], {'fields': ['name','company_id'], 'limit': 1})
            if src_quotation:
                #send mail for the appro
                ir_mail_server = self.env['ir.mail_server']
                msg = ir_mail_server.build_email(str(lead.user_id.email), [str(lead.src_email_answer)+';'+str(lead.section_id.user_id.login)+';'+str(lead.user_id.email)], _("Request from CRM for quotation:  ")+src_quotation[0]['name'], message)
                #msg = ir_mail_server.build_email('nessrine.hlaiem@cmctunisia.com', ['nessrine.hlaiem@christineconfection.com'], _("Request from CRM for quotation:  ")+src_quotation[0]['name'], message)
                ir_mail_server.send_email(msg)

                #synch the request
                src_quot_update = target_connection.execute_kw(db_target, uid_target, password_target, 'sale.order','write', [[src_quotation[0]['id']], { 'reason_of_lost': _(lead.reason_of_lost),'request_description':_(lead.note)}])
        except Exception, e:
            raise Warning( _("Unable to search the quotation. 'Error: %s'") % e)

        return True


    def case_mark_lost(self, cr, uid, ids, context=None):
        """ Mark the case as lost: state=cancel and probability=0
        """
        stages_leads = {}
        for lead in self.browse(cr, uid, ids, context=context):
            if not lead.reason_of_lost or not lead.note:
                raise osv.except_osv(_('Warning!'),
                    _('Reason of lost is required'))

            stage_id = self.stage_find(cr, uid, [lead], lead.section_id.id or False, [('probability', '=', 0.0), ('on_change', '=', True), ('sequence', '>', 1)], context=context)
            if stage_id:
                if stages_leads.get(stage_id):
                    stages_leads[stage_id].append(lead.id)
                else:
                    stages_leads[stage_id] = [lead.id]
            else:
                raise osv.except_osv(_('Warning!'),
                    _('To relieve your sales pipe and group all Lost opportunities, configure one of your sales stage as follow:\n'
                        'probability = 0 %, select "Change Probability Automatically".\n'
                        'Create a specific stage or edit an existing one by editing columns of your opportunity pipe.'))
            if lead.src_email_answer:
                try:
                    message = _("The opportunity is lost because of ")+_(lead.reason_of_lost) or ''+ "\n" + _(lead.note) or ''
                    lead._send_request(lead,message)
                except Exception, e:
                    raise Warning( _("Unable to send request for appro. 'Error: %s'") % e)
        for stage_id, lead_ids in stages_leads.items():
            self.write(cr, uid, lead_ids, {'stage_id': stage_id}, context=context)



        return True


    def case_mark_won(self, cr, uid, ids, context=None):
        """ Mark the case as won: state=done and probability=100
        """
        stages_leads = {}
        for lead in self.browse(cr, uid, ids, context=context):
            stage_id = self.stage_find(cr, uid, [lead], lead.section_id.id or False, [('probability', '=', 100.0), ('on_change', '=', True)], context=context)
            if stage_id:
                if stages_leads.get(stage_id):
                    stages_leads[stage_id].append(lead.id)
                else:
                    stages_leads[stage_id] = [lead.id]
            else:
                raise osv.except_osv(_('Warning!'),
                    _('To relieve your sales pipe and group all Won opportunities, configure one of your sales stage as follow:\n'
                        'probability = 100 % and select "Change Probability Automatically".\n'
                        'Create a specific stage or edit an existing one by editing columns of your opportunity pipe.'))

            if lead.src_email_answer:
                try:
                    message = _("The opportunity is won")
                    lead.write({'note':_(lead.note) or ''+'\n'+ message})
                    lead._send_request(lead,message)
                except Exception, e:
                    raise Warning( _("Unable to send request for appro. 'Error: %s'") % e)
        for stage_id, lead_ids in stages_leads.items():
            self.write(cr, uid, lead_ids, {'stage_id': stage_id}, context=context)
        return True


    def write(self, cr, uid, ids, vals, context=None):
        # stage change: update date_last_stage_update
        if 'stage_id' in vals:
            vals['date_last_stage_update'] = fields.datetime.now()
        if vals.get('user_id'):
            vals['date_open'] = fields.datetime.now()
        # stage change with new stage: update probability and date_closed
        if vals.get('stage_id') and not vals.get('probability'):
            onchange_stage_values = self.onchange_stage_id(cr, uid, ids, vals.get('stage_id'), context=context)['value']
            vals.update(onchange_stage_values)
            print vals.get('stage_id')

            for lead in self.browse(cr, uid, ids, context=context):
                stage_lost = self.stage_find(cr, uid, [lead], lead.section_id.id or False, [('probability', '=', 0.0), ('on_change', '=', True), ('sequence', '>', 1)], context=context)
                stage_won = self.stage_find(cr, uid, [lead], lead.section_id.id or False, [('probability', '=', 100.0), ('on_change', '=', True)], context=context)
                if vals.get('stage_id') == stage_lost:
                    if lead.src_email_answer:
                        try:
                            message = _("The opportunity is lost because of ") + _(lead.reason_of_lost) or '' + "\n" + _(
                                lead.note) or ''
                            lead._send_request(lead, message)
                        except Exception, e: raise Warning(_("Unable to send request for appro. 'Error: %s'") % e)
                elif vals.get('stage_id') == stage_won:
                    if lead.src_email_answer:
                        try:
                            message = _("The opportunity is won")
                            lead.write({'note': _(lead.note) or '' + '\n' + message})
                            lead._send_request(lead, message)
                        except Exception, e: raise Warning(_("Unable to send request for appro. 'Error: %s'") % e)
        return super(crm_lead, self).write(cr, uid, ids, vals, context=context)


    @api.model
    def send_alert_unanswered_opportunities(self):
        parameter_obj = self.env['ir.config_parameter']
        param_alert_email_to_cc = parameter_obj.get_param('unanswered_opportunities_alert_email_to_cc')
        param_alert_email_from = parameter_obj.get_param('alert_email_from')
        param_interval_of_days = parameter_obj.get_param('unanswered_opportunities_interval_of_days')

        users = self.env['res.users'].search([])
        for user in users:
            email_to = ''
            if user.partner_id:
                if user.partner_id.email:
                    email_to += user.partner_id.email

            crm_stages = self.env['crm.case.stage'].search([('name', 'in', ['Won', 'Lost'])])
            crm_stage_ids = []
            for crm_stage in crm_stages:
                crm_stage_ids.append(crm_stage.id)

            crm_leads = self.env['crm.lead'].search([('create_date','<',(date.today() - timedelta(days=int(param_interval_of_days))).isoformat()), ('stage_id', 'not in', crm_stage_ids), ('user_id', '=', user.id), ('name', '=', 'Devis pour instance')], order='create_date desc')
            if crm_leads and email_to != '':
                message_body = _("Hello") + (" <b>%s</b>,") % (user.name)
                message_body += '<br/><br/>'
                message_body += _('We inform you that there is %s unconfirmed opportunity (s) within %s days as agreed in the instance proceeding.') % (len(crm_leads), param_interval_of_days)
                message_body += '<br/><br/>'
                message_body += _('Here is the list of unanswered opportunities:')
                message_body += '<br/>'
                message_body += '<table border="1" width="100%" cellpadding="0">'
                message_body += '<tr>'
                message_body += '<td><b>' + _('Creation Date') + '</b></td>'
                message_body += '<td><b>' + _('Subject') + '</b></td>'
                message_body += '<td><b>' + _('Partner') + '</b></td>'
                message_body += '<td><b>' + _('Stage') + '</b></td>'
                message_body += '</tr>'
                for crm_lead in crm_leads:
                    message_body += '<tr>'
                    message_body += '<td>' + datetime.strptime(crm_lead.create_date, '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y') + '</td>'
                    message_body += '<td>' + crm_lead.name + '</td>'
                    message_body += '<td>' + crm_lead.partner_id.name + '</td>' if crm_lead.partner_id else '<td></td>'
                    message_body += '<td>' + _(crm_lead.stage_id.name) + '</td>'
                    message_body += '</tr>'
                message_body += '</table>'

                ir_mail_server = self.env['ir.mail_server']
                object = _("Alert for unanswered opportunities")
                msg = ir_mail_server.build_email(param_alert_email_from, [email_to], object, message_body, [param_alert_email_to_cc], None, False,
               None, None, None, False, 'html', None, None, 'html')
                ir_mail_server.send_email( msg)
        return True
