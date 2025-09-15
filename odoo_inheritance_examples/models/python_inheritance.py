# -*- coding: utf-8 -*-
"""
Python Inheritance Examples
أمثلة على الوراثة في Python

هذا الملف يحتوي على أمثلة لـ:
1. إنشاء Classes جديدة ترث من Model, TransientModel, AbstractModel
2. تجاوز الدوال (Method Override) مع إضافة منطق جديد
"""

from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError
import logging

_logger = logging.getLogger(__name__)


class BaseModel(models.AbstractModel):
    """
    مثال على AbstractModel - نموذج مجرد
    يمكن استخدامه كقاعدة للوراثة
    """
    _name = 'base.example'
    _description = 'Base Example Model'

    # حقول مشتركة
    name = fields.Char('Name', required=True)
    description = fields.Text('Description')
    active = fields.Boolean('Active', default=True)
    create_date = fields.Datetime('Created On', readonly=True)
    write_date = fields.Datetime('Last Updated On', readonly=True)

    @api.model
    def create(self, vals):
        """تجاوز دالة الإنشاء"""
        _logger.info("Creating new record with values: %s", vals)
        return super().create(vals)

    def write(self, vals):
        """تجاوز دالة التحديث"""
        _logger.info("Updating record %s with values: %s", self.ids, vals)
        return super().write(vals)


class TransientModelExample(models.TransientModel):
    """
    مثال على TransientModel - نموذج مؤقت
    البيانات تُحذف تلقائياً بعد فترة
    """
    _name = 'transient.example'
    _description = 'Transient Model Example'

    name = fields.Char('Name', required=True)
    partner_id = fields.Many2one('res.partner', 'Partner')
    amount = fields.Float('Amount')
    notes = fields.Text('Notes')

    def action_process(self):
        """معالجة البيانات"""
        for record in self:
            _logger.info("Processing transient record: %s", record.name)
            # معالجة البيانات هنا
            pass


class SaleOrderInheritance(models.Model):
    """
    مثال على تجاوز دالة في sale.order
    """
    _inherit = 'sale.order'

    # إضافة حقول جديدة
    property_id = fields.Many2one('property', 'Property')
    delivery_notes = fields.Text('Delivery Notes')
    special_instructions = fields.Text('Special Instructions')
    is_urgent = fields.Boolean('Urgent Order', default=False)

    @api.model
    def create(self, vals):
        """تجاوز دالة الإنشاء"""
        # إضافة منطق قبل الإنشاء
        if vals.get('is_urgent'):
            vals['name'] = f"URGENT-{vals.get('name', '')}"
        
        _logger.info("Creating sale order with property: %s", vals.get('property_id'))
        
        # استدعاء الدالة الأصلية
        result = super().create(vals)
        
        # إضافة منطق بعد الإنشاء
        if result.property_id:
            result._send_property_notification()
        
        return result

    def write(self, vals):
        """تجاوز دالة التحديث"""
        # تسجيل التغييرات
        if 'state' in vals:
            _logger.info("Order %s state changed to: %s", self.name, vals['state'])
        
        return super().write(vals)

    def action_confirm(self):
        """تجاوز دالة تأكيد الطلب"""
        # التحقق من الشروط المطلوبة
        if self.is_urgent and not self.property_id:
            raise UserError("الطلبات العاجلة تتطلب تحديد العقار!")
        
        # استدعاء الدالة الأصلية
        result = super().action_confirm()
        
        # إضافة منطق جديد بعد التأكيد
        _logger.info("Order %s confirmed successfully", self.name)
        
        if self.property_id:
            self._update_property_status()
        
        # إرسال إشعار
        self._send_confirmation_notification()
        
        return result

    def action_cancel(self):
        """تجاوز دالة إلغاء الطلب"""
        # التحقق من إمكانية الإلغاء
        if self.state == 'done':
            raise UserError("لا يمكن إلغاء طلب مكتمل!")
        
        result = super().action_cancel()
        
        # إعادة تعيين حالة العقار
        if self.property_id:
            self.property_id.write({'status': 'available'})
        
        _logger.info("Order %s cancelled", self.name)
        return result

    def _send_property_notification(self):
        """إرسال إشعار متعلق بالعقار"""
        if self.property_id:
            message = f"تم ربط الطلب {self.name} بالعقار {self.property_id.name}"
            self.message_post(body=message)

    def _update_property_status(self):
        """تحديث حالة العقار"""
        if self.property_id:
            self.property_id.write({'status': 'reserved'})

    def _send_confirmation_notification(self):
        """إرسال إشعار التأكيد"""
        message = f"تم تأكيد الطلب {self.name} بنجاح"
        if self.property_id:
            message += f" للعقار {self.property_id.name}"
        
        self.message_post(body=message)

    @api.onchange('property_id')
    def _onchange_property_id(self):
        """عند تغيير العقار"""
        if self.property_id:
            self.delivery_notes = f"تسليم للعقار: {self.property_id.address}"
            self.special_instructions = self.property_id.special_instructions or ""

    @api.constrains('amount_total')
    def _check_amount_total(self):
        """التحقق من المبلغ الإجمالي"""
        for order in self:
            if order.amount_total > 100000 and not order.is_urgent:
                raise ValidationError("الطلبات التي تزيد عن 100,000 تتطلب موافقة خاصة!")


class ResPartnerInheritance(models.Model):
    """
    مثال على إضافة حقول للعميل
    """
    _inherit = 'res.partner'

    # إضافة حقول جديدة
    customer_type = fields.Selection([
        ('individual', 'فرد'),
        ('company', 'شركة'),
        ('government', 'حكومي')
    ], string='نوع العميل', default='individual')
    
    property_count = fields.Integer('عدد العقارات', compute='_compute_property_count')
    is_vip = fields.Boolean('عميل مميز', default=False)
    credit_limit = fields.Float('حد الائتمان')
    preferred_language = fields.Selection([
        ('ar', 'العربية'),
        ('en', 'English'),
        ('fr', 'Français')
    ], string='اللغة المفضلة', default='ar')

    @api.depends('property_ids')
    def _compute_property_count(self):
        """حساب عدد العقارات"""
        for partner in self:
            partner.property_count = len(partner.property_ids)

    @api.model
    def create(self, vals):
        """تجاوز دالة الإنشاء"""
        # إضافة منطق للعملاء المميزين
        if vals.get('is_vip'):
            vals['credit_limit'] = vals.get('credit_limit', 0) + 50000
        
        return super().create(vals)

    def action_view_properties(self):
        """عرض العقارات المرتبطة بالعميل"""
        return {
            'type': 'ir.actions.act_window',
            'name': f'عقارات {self.name}',
            'res_model': 'property',
            'view_mode': 'tree,form',
            'domain': [('partner_id', '=', self.id)],
            'context': {'default_partner_id': self.id},
        }
