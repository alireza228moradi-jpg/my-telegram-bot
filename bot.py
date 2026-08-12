import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime
import threading
import time

# خواندن توکن از متغیر محیطی (Railway)
TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = "@denttweet"
ADMIN_ID = 7683384338

if not TOKEN:
    raise ValueError("BOT_TOKEN پیدا نشد! تو متغیرهای محیطی Railway ست کن.")

# ================= آمار =================
total_downloads = 0
downloads_per_resource = {}
user_joins = 0

# ================= RESOURCES (کامل) =================
RESOURCES = {
    # کتاب‌های اولیه
    "peterson": {"name": "📚 پیترسون جراحی فک و صورت CDR 2019", "file_id": "BQACAgQAAxkBAAMZalP434Tp0uTnPQSAU8RdxSBSYUUAAhsdAAJYgklRctUyAyY8Hgc8BA"},
    "profit": {"name": "📚 پروفیت ارتودنسی CDR 2019", "file_id": "BQACAgQAAxkBAAMaalP43zt3YNqdPcjbieBd5DznZ-EAAvciAAIyJ1FRzUZmO-mVA_g8BA"},
    "fallas": {"name": "📚 فالاس سیستمیک CDR 2019", "file_id": "BQACAgQAAxkBAAMbalP430FJcTtEEQ21dsaX8EdUVpcAAkEbAALk-mBRTSfXOGuwZdg8BA"},
    "elm_honar": {"name": "📚 مبانی دندانپزشکی ترمیمی علم و هنر CDR 2019", "file_id": "BQACAgQAAxkBAAMcalP431n998ocq63w2mgAAR3VsVTGAAIVGgACY-iJUY36RVZ1MpX4PAQ"},
    "mcdonald": {"name": "📚 مک دونالد دندانپزشکی کودکان CDR 2016", "file_id": "BQACAgQAAxkBAAMdalP439CbEz7TIw5Yp0r9dPvboSsAAmYfAALDZcFR8--f_I4n0rQ8BA"},
    "ajlali": {"name": "📚 کتاب پروتز کامل دکتر اجلالی", "file_id": "BQACAgQAAxkBAAMXalP43yjTji7yYijIV4zN44q_JyMAAv0aAAKrkDBRHzRV6SJ4Rlc8BA"},
    "carranza": {"name": "📚 مرور جامع پریو کارنزا ۲۰۲۴", "file_id": "BQACAgQAAxkBAAMYalP431Ee1nxU0qjhFaMx3vMlLR4AAtIbAAJYgkFRQzWcMxXqe8w8BA"},
    # ویدیوها
    "video1": {"name": "🎥 اکس دندان قدامی بدون تروما", "file_id": "BAACAgQAAxkBAAM_alQGezpuFJjrGTNBCXzC4kTzEYgAApEbAAIEZ4hRN1LnaneRxgw8BA"},
    "video2": {"name": "🎥 اکسس مولر دوم مندیبل", "file_id": "BAACAgQAAxkBAAM-alQGe_SsMTZCKSM__XZRY1n6aPAAAokaAAKn3yBRXM4mIR7WEDw8BA"},
    "video3": {"name": "🎥 آموزش قرار دادن پلاگ mta", "file_id": "BAACAgQAAxkBAANAalQGe7sPaSRnQSRBQHvCr-Zap_8AAhEcAALhcmFS-WMJUgVG6hY8BA"},
    # کتاب‌های قبلی
    "anatomy_anterior": {"name": "📚 جلد اول آناتومی دندان‌های قدامی", "file_id": "BQACAgQAAxkBAAIBH2pYDTSPUwnLb3unXga7C34cjdd7AAKgIwACfr3BUlrSJUaGuI98PQQ"},
    "prosthodontics_fixed": {"name": "📚 اساسات پروتز ثابت", "file_id": "BQACAgQAAxkBAAIBIGpYDTSdw8VuTBs3My2zh181oXN6AAKhIwACfr3BUrXqWxT4-ElDPQQ"},
    "anatomy_posterior": {"name": "📚 جلد دوم آناتومی مختصر دندان‌های خلفی", "file_id": "BQACAgQAAxkBAAIBIWpYDTS0R-0bAAG2LC6TNySFUa7VkQACoiMAAn69wVJj2v2UkOAB-z0E"},
    "sariri_pharm": {"name": "📚 فارماکولوژی ساریری قسمت ۱", "file_id": "BQACAgQAAxkBAAIBImpYDTQnYXUddfRUr0Bpcn3_etR-AAKjIwACfr3BUq0nisdL4YoWPQQ"},
    "dental_equipment": {"name": "📚 وسایل و تجهیزات دندانپزشکی", "file_id": "BQACAgQAAxkBAAIBI2pYDTTwpNEcQjqlBGck1bGdahVdAAKkIwACfr3BUuOEaNk8OgzEPQQ"},
    "partial_denture": {"name": "📚 پروتز پارسیل متحرک", "file_id": "BQACAgQAAxkBAAIBJGpYDTSqSi6Qw2ad8srnJtG4BY7dAAKlIwACfr3BUqwFS8JUm-_vPQQ"},
    "endodontics": {"name": "📚 کتاب اندودنتیکس", "file_id": "BQACAgQAAxkBAAIBJWpYDTTa0uu48x9cu5gkbDDcDTj3AAKmIwACfr3BUul7Cuy6dtDjPQQ"},
    "ortho_sem9": {"name": "📚 کتاب ارتودنسی سمستر ۹", "file_id": "BQACAgQAAxkBAAIBJmpYDTRPGPGpnt5oQsFaHDRuMBYwAAKnIwACfr3BUvLf4EPfL4ubPQQ"},
    "oral_physiology": {"name": "📚 فیزیولوژی حفره دهان", "file_id": "BQACAgQAAxkBAAIBJ2pYDTTtl4WBPAx8nECxvOmAxpaSAAKoIwACfr3BUnTV6CUAAdviQD0E"},
    "hilton_anatomy": {"name": "📚 آناتومی دندان هیلتون", "file_id": "BQACAgQAAxkBAAIBKGpYDTREitcqw8nnSIJFGXyVVSa_AAKpIwACfr3BUlHDzhmB0l5GPQQ"},
    "fixed_prostho_principles": {"name": "📚 اصول و مبانی کاربردی در پروتز ثابت", "file_id": "BQACAgQAAxkBAAIBKWpYDTR0CyC_QpAHUsEeVixXfE6WAAKqIwACfr3BUtvfUf6_GcvuPQQ"},
    "oral_medicine_razia": {"name": " Oral Medicine Dr. Razia Rabizada 2020📚", "file_id": "BQACAgQAAxkBAAIBKmpYDTScelLDXGcRJTE7sDDdLtWbAAKrIwACfr3BUgF1R_vrvV2wPQQ"},
    "occlusion": {"name": "📚 اکلوژن چیست و چرا اکلوژن", "file_id": "BQACAgQAAxkBAAIBK2pYDTQekpjCnjtIAAHKbdOBeOiyYwACrCMAAn69wVLFw0mOWYHWdj0E"},
    "local_anesthesia": {"name": "📚 بی‌حسی موضعی در دندانپزشکی", "file_id": "BQACAgQAAxkBAAIBLGpYDTUY8AIz9qSzGzL7ht95qWzLAAKtIwACfr3BUgvhnb8x-nhpPQQ"},
    "radiography": {"name": "📚 تفسیر رادیوگرافی دندانی", "file_id": "BQACAgQAAxkBAAIBLWpYDTXGNkxC_kSSDYh4nS8pFQquAAKvIwACfr3BUr_EgGXGflqyPQQ"},
    "hilton_morphology": {"name": "📚 مورفولوژی و آناتومی هیلتون", "file_id": "BQACAgQAAxkBAAIBLmpYDTa0KqUehiXdRQABPqq6cQ7TugACsCMAAn69wVLD4qWPsPel1D0E"},
    "oral_pathology": {"name": "📚 پاتولوژی حفره دهان", "file_id": "BQACAgQAAxkBAAIBMGpYDTbOI3YTvOCO4h_9Rf2ijLy1AAKxIwACfr3BUri6cncia_AmPQQ"},
    "fixed_prostho_1": {"name": "📚 اصول و مبانی کاربردی در پروتز ثابت ۱", "file_id": "BQACAgQAAxkBAAIBMWpYDTZwFzS_Ii1CgFt__S7RN516AAKyIwACfr3BUpHjFrjhEwjEPQQ"},
    "clear_aligner": {"name": " Clear Aligner Technique📚", "file_id": "BQACAgQAAxkBAAIBMmpYDTaA1sLgplh87U6TxPNO-9tFAAIqFwAC7fvxUkVyiYcdi1TxPQQ"},
    "ddq_torabi": {"name": " DDQ Torabi📚", "file_id": "BQACAgQAAxkBAAIBM2pYDTaLDCWCR2It2czZgsaGsWqBAAJfFwACD4BBU-UzHfJD-revPQQ"},
    "biomimetic": {"name": " Biomimetic Restorative Dentistry📚", "file_id": "BQACAgQAAxkBAAIBNmpYDTZXMuBMSTekKLQwpCfrsneGAAIaEQACd79oUu1hd_D4vfwiPQQ"},
    "white_farrow_29": {"name": "📚 فصل ۲۹ وایت فارو ۲۰۱۹", "file_id": "BQACAgEAAxkBAAIBN2pYDTYaQUre5O6zpQABPBoTKvY6QwACEAUAAsNceEb_6HV_c-BuzD0E"},
    "white_farrow_summary": {"name": "📚 خلاصه فصل ۲۹ وایت فارو ۲۰۱۹", "file_id": "BQACAgEAAxkBAAIBOGpYDTYQ2afhOFIx0AjipwluKbodAAIPBQACw1x4RqC7ubozlG-KPQQ"},
    "pediatric_pharm": {"name": "📚 آشنایی با داروها و نسخه‌نویسی در دندانپزشکی کودکان", "file_id": "BQACAgQAAxkBAAIBOWpYDTYZeNYeOuc8R7mwQX56vWMhAALhGQAClRVoUe8uOwTvloQOPQQ"},
    # کتاب‌های جدید
    "saving_implants": {"name": " Saving Dental Implants📚", "file_id": "BQACAgQAAxkBAAIF7mpgvSmIGr7lZtL_8h9tf_hukqD_AAJ4FwACbo0oULoJqnFPgEGoPQQ"},
    "removable_prostho": {"name": " Removable Prosthodontics at a Glance📚", "file_id": "BQACAgIAAxkBAAIF72pgvSlVGjFa9h5k9TjpnMasdXReAAIZCAACUtuxSXHM4oyt06bvPQQ"},
    "implant_overdentures": {"name": " Clinical and Laboratory Manual of Implant Overdentures📚", "file_id": "BQACAgIAAxkBAAIF8GpgvSmZNyVbXfL2OAYvlbKauxOqAAJdBgACwJYJSaE3IdzAqDGoPQQ"},
    "dental_implant_prosthetics": {"name": " Dental Implant Prosthetics 2nd Edition📚", "file_id": "BQACAgIAAxkBAAIF8WpgvSn6p8GZ_ZOSAR9lZOl62fZ0AAJeBAACXsjgSZ4SSdkElncTPQQ"},
    "esthetic_rehab_fradeani": {"name": " Esthetic Rehabilitation Fradeani📚", "file_id": "BQACAgEAAxkBAAIF8mpgvSnWQT9-_HIEHnfEJok4aL7JAAI6AQACUpMoRgNhUR6CYhS4PQQ"},
    "fusion_ceramic": {"name": " Fusion Art and Nature Ceramic📚", "file_id": "BQACAgIAAxkBAAIF9GpgvSm4jwbxOxpT8yT7-Rfkbb0zAALJcwAC6GK5S46xnpK9P0jiPQQ"},
    "goldstein_esthetics": {"name": " Ronald E. Goldstein's Esthetics in Dentistry📚", "file_id": "BQACAgIAAxkBAAIF9WpgvSkoystatqsew11ifZLF48F6AAJ9BQACxPFoS5ysIxlPPI9NPQQ"},
    "biomimetic_vol1": {"name": " Biomimetic Restorative Dentistry Vol 1📚", "file_id": "BQACAgIAAxkBAAIF9mpgvSnmILGlfIGaOZ5aw9IHvI3kAAJWJgACRWw5S-1M-0lNyEDuPQQ"},
    "biomimetic_vol2": {"name": " Biomimetic Restorative Dentistry Vol 2📚", "file_id": "BQACAgIAAxkBAAIF92pgvSl7qL5lT6cUEjNmD5r190mtAAJXJgACRWw5S7wayPN3ED0SPQQ"},
    "lindhe_periodontology": {"name": " Lindhe’s Clinical Periodontology📚", "file_id": "BQACAgUAAxkBAAIF-WpgvSmbVeF3feGlWX-ht40FxU5PAAIwBAAC2xHxVe75V-irNXIMPQQ"},
    "carranza_essentials": {"name": " Newman and Carranza’s Essentials📚", "file_id": "BQACAgQAAxkBAAIF-mpgvSnpJsMQGUUduDDcDeldj28EAAIECwACem2pUvW-gU9iPCP3PQQ"},
    "emergency_dental": {"name": "📚 کنترل اورژانس های مطب دندانپزشکی", "file_id": "BQACAgQAAxkBAAIF_WpgvSlsEklI90-T-9PyUd6jD91BAAJECQACtEC5Ulim0eJtS44_PQQ"},
    "phillips_dental_materials": {"name": " Phillips' Science of Dental Materials📚", "file_id": "BQACAgUAAxkBAAIF_2pgvSltjlmgWDvhGRSJJ8iqoAABRQAClQMAAo4kEFZyab7iqJ6lQz0E"},
    "intro_dental_materials": {"name": " Introduction to Dental Materials 5e📚", "file_id": "BQACAgQAAxkBAAIGAWpgvSls-CwfUNSdfVlincLFbJqvAAIqFwAC93-pUJWQaz0Ih761PQQ"},
    "ortho_biomechanics": {"name": " Orthodontic Biomechanics📚", "file_id": "BQACAgIAAxkBAAIGAmpgvSmmI0uKcjgFR45CY2gYPOXXAAKaBgACRkQJSyoBk7v309-tPQQ"},
    "invisalign_guide": {"name": " The Insider's Guide to Invisalign📚", "file_id": "BQACAgQAAxkBAAIGBGpgvSnAHhUWJS2p30tGaKRlwgXlAAJqCgACUG-4Ur5MkwMzKZ7vPQQ"},
    "head_neck_imaging": {"name": " Head and Neck Imaging📚", "file_id": "BQACAgIAAxkBAAIGBWpgvSlML4w7zd9gEpHpK1UURC5fAAL3DwACu6ORSwABXRp7SnAHOD0E"},
    # آخرین بچ
    "andishi_eslami": {"name": "📚 اندیشه اسلامی ۱", "file_id": "BQACAgQAAxkBAAIGZmpgvy9oJs8sw5-hAxoperNIVnmcAAJcDgACeKdZUsbeatVRDgFbPQQ"},
    "gray_anatomy": {"name": "📚 گری (آناتومی)", "file_id": "BQACAgQAAxkBAAIGZ2pgvy8OtofI-4EemJR6Upn9hk2EAALODgACeKdZUj_Bdu33wZ4cPQQ"},
    "netter": {"name": "📚 نتر Atlas of Human Anatomy", "file_id": "BQACAgQAAxkBAAIGaGpgvy8f4BE8LzkorRY0GM7I4AnWAAL4DgACrUNgUmyPIa9wSBJSPQQ"},
    "rohen_atlas": {"name": " Anatomy a Photographic Atlas Rohen📚", "file_id": "BQACAgQAAxkBAAIGaWpgvy-isYZt5bmWzkGzOmQfTTxKAAL6DgACrUNgUr9XfuI8v3qwPQQ"},
    "special_medical": {"name": "📚 کتاب ویژه پزشکی", "file_id": "BQACAgQAAxkBAAIGampgvy8RtdUgd7MFhIY4xu4607__AAJgDwACrUNgUvVxn4wQRyzrPQQ"},
    "dollin_biochem1": {"name": "📚 بیوشیمی دولین جلد اول", "file_id": "BQACAgQAAxkBAAIGbGpgvy_3JD-sF2I2jy4aO78Y7trOAAJ7DwACrUNgUmy7TmbB74qyPQQ"},
    "dollin_biochem2": {"name": "📚 بیوشیمی دولین جلد دوم", "file_id": "BQACAgQAAxkBAAIGbWpgvy8-oJk-subkxSmrv6DN5OJgAAJ6DwACrUNgUmL0Pal_m7DVPQQ"},
    "jawetz_persian": {"name": "📚 جاوتز فارسی", "file_id": "BQACAgQAAxkBAAIGbmpgvy_g0Lyt52OMo7oX021oRv8-AAKuDwACrUNgUpUa7YCkUl5BPQQ"},
    "jawetz_english": {"name": "📚 جاوتز انگلیسی", "file_id": "BQACAgQAAxkBAAIGb2pgvy-iCA6ro1cTp4p6t3ANfY1wAAKvDwACrUNgUgIcNIjJJ-s1PQQ"},
    "guyton1": {"name": "📚 فیزیولوژی گایتون جلد اول", "file_id": "BQACAgQAAxkBAAIGcGpgvy9eIgkwv8B98ouf0vH3kn55AALsDwACrUNgUpfs03DJPzl8PQQ"},
    "guyton2": {"name": "📚 فیزیولوژی گایتون جلد دوم", "file_id": "BQACAgQAAxkBAAIGcWpgvy96UM77U0xHPAeOeheIgTjUAALvDwACrUNgUjywi6t6vz6IPQQ"},
    "family_population": {"name": "📚 کتاب دانش خانواده و جمعیت", "file_id": "BQACAgQAAxkBAAIGcmpgvy-Mgh1cN4tG46vOdPZ98lSFAAKIEAACrUNgUr27nL6Tk0JEPQQ"},
    "history_islam": {"name": "📚 کتاب تاریخ تحلیلی صدر اسلام", "file_id": "BQACAgQAAxkBAAIGc2pgvy-zMG7NW4riCZQWieIESP7eAAIEEAACrUNgUmxE5_5IbNRPPQQ"},
    "islamic_revolution": {"name": "📚 کتاب انقلاب اسلامی", "file_id": "BQACAgQAAxkBAAIGdGpgvy9pTWUzR64S_wdgp_OaLhbDAAKbEAACrUNgUlTF9rzm6XuRPQQ"},
    "emery_genetics": {"name": " Emery’s Elements of Medical Genetics📚", "file_id": "BQACAgQAAxkBAAIGdWpgvy-FJ-fPt6XoAR49Lxl2w05MAAIyEAACrUNgUn1hyrd1vpn8PQQ"},
    "thompson_genetics": {"name": " Thompson and Thompson Genetics in Medicine📚", "file_id": "BQACAgQAAxkBAAIGdmpgvy9pHH7yVJQhJPNEx_Tuj8ziAAIzEAACrUNgUuKG6T3ZjxamPQQ"},
    "snell_neuroanatomy": {"name": "📚 نوروآناتومی بالینی اسنل ۲۰۱۹", "file_id": "BQACAgQAAxkBAAIGd2pgvy9zkX6rMPi8D02zgyAwFxnPAAJIEAACrUNgUsudYNsaCkBJPQQ"},
    "snell_neuroanatomy_eng": {"name": "📚 نوروآناتومی بالینی اسنل انگلیسی", "file_id": "BQACAgQAAxkBAAIGeGpgvy_UOLnBMrN5UAlkem8Y_ML5AAJGEAACrUNgUlI333c7TTPEPQQ"},
    "ten_cate_histology": {"name": " Ten Cate's Oral Histology📚", "file_id": "BQACAgQAAxkBAAIGeWpgvy8AAR3SEjpjbPhg8Avl6DkN7wACVhAAAq1DYFL8xoKRVY424T0E"},
    "aieen_zendegi": {"name": "📚 کتاب آئین زندگی", "file_id": "BQACAgQAAxkBAAIGempgvy_FbVDXwBmTTJhxYAqzSzneAALnEAACrUNgUrD2QJEsfkKZPQQ"},
    "white_pharoah_radiology2": {"name": " White and Pharoah's Oral Radiology📚", "file_id": "BQACAgQAAxkBAAIGe2pgvy9O-JJp0cwehwWV6hqFSmEFAALFDgACE7A4UhuA6k5C2nLIPQQ"},
    "abbas_immunology_persian": {"name": "📚 ایمونولوژی ابوالعباس", "file_id": "BQACAgQAAxkBAAIGfGpgvy8hQA7-4k6PwbO5awn1qNUfAALyDAACrUNoUikWDq7z7KkPPQQ"},
    "abbas_immunology": {"name": " Immunology Abul K. Abbas 9th📚", "file_id": "BQACAgQAAxkBAAIGfWpgvy8HNZiwlfa_drOVFsHuvBtKAALzDAACrUNoUnhfCl0hyYpCPQQ"},
    "robbins_pathology": {"name": "📚 پاتولوژی رابینز", "file_id": "BQACAgQAAxkBAAIGfmpgvy934seqlcn-FrWuLED4XK91AAISDQACrUNoUt3N_lH2tG1nPQQ"},
    "wheeler_dental_anatomy": {"name": " Wheeler’s Dental Anatomy📚", "file_id": "BQACAgQAAxkBAAIGf2pgvy9OazZt4FgjpmWGPlT8LKgjAAIpDQACrUNoUqGzahyIy9tZPQQ"},
    "dental_terminology": {"name": " Dental Terminology📚", "file_id": "BQACAgQAAxkBAAIGgGpgvy-2Jgz1bLNnoTbXcllr3UMuAAJnDwACi9L4UIzpOlzhiM3EPQQ"},
    "elm_honar_kasra": {"name": "📚 علم و هنر ترمیمی ترجمه کسری طبری", "file_id": "BQACAgQAAxkBAAIGgWpgvy9ZJOJ5d01dTPm1TMTufP4ZAALVEQAC0rM5U36KEAV2zYFhPQQ"},
    "sturdevant_operative_new": {"name": " Sturdevant’s Art and Science of Operative Dentistry📚", "file_id": "BQACAgQAAxkBAAIGgmpgvy987dZRqWxD5dU07pI50XlOAAJ7AwACRNqQUt-iIdQ0J6hiPQQ"},
    "diagnostic_morphology": {"name": "📚 نکات تشخیصی مورفولوژی دندان", "file_id": "BQACAgQAAxkBAAIGhGpgvy_6XNROhiMI6zzxrEjMQk_UAALXEQAC0rM5U-UCDZvzLCv_PQQ"},
    "malamed_new": {"name": "📚 کتاب CDR مالامد", "file_id": "BQACAgQAAxkBAAIGhWpgvy8AATV8x0G1CQABnLXN2-erLToAAuARAALSszlTp3marrNoj949BA"},
    "communication_skills_student": {"name": "📚 کتاب دانشجو آموزش مهارت‌های ارتباطی", "file_id": "BQACAgQAAxkBAAIGh2pgvy8IQgcGsNwd0Lbc5uGM_JdbAALBDgAC0rNBU2-A6Lx11onHPQQ"},
    "communication_skills_teacher": {"name": "📚 کتاب استاد آموزش مهارت‌های ارتباطی", "file_id": "BQACAgQAAxkBAAIGiGpgvy_fZ37hp59XpyiG-g4JDYM0AALCDgAC0rNBUxIvpsBpJ7KKPQQ"},
    "color_atlas_common": {"name": " Color Atlas of Common Oral Diseases📚", "file_id": "BQACAgQAAxkBAAIGiWpgvy9du_QAARqhOTWbaMM5KxD1HwAC5gwAAm50CFP6xnl50kEObz0E"},
    "peterson_ch1": {"name": "📚 فصل اول پیترسون (هاپ)", "file_id": "BQACAgQAAxkBAAIGimpgvy_D-NRHqIlMxjGEdsMogBEsAALFDgAC0rNBU5xkGYy-ayVsPQQ"},
    "carranza_2019_new": {"name": " Fermin A. Carranza 2019📚", "file_id": "BQACAgEAAxkBAAIGi2pgvy_YwwNkPVsrc8jz2DqoV3OvAAIpAAPOo3lEvPhk1KN8raI9BA"},
    "national_endo": {"name": "📚 کتاب ملی اندودانتیکس", "file_id": "BQACAgQAAxkBAAIGkGpgvy83mDnddjY6syeLzDY_JaweAALbCgACzL84UAABY-xjnw8ysT0E"},
    "oral_maxillofacial_radiology": {"name": " Atlas of Oral and Maxillofacial Radiology📚", "file_id": "BQACAgIAAxkBAAIGkWpgvy8vCN-eUolxNWkVqzuUSR4wAAIzAAOMpolJZqwCDQQkzTk9BA"},
    "craig_materials": {"name": "📚 مبانی مواد کریگ 2019", "file_id": "BQACAgQAAxkBAAIGkmpgvy8Xjbi5jNzLxFPUum77lB-EAAJzEQACZWTpU3CZXJiuM34uPQQ"},
    "neville_pathology": {"name": " Oral and Maxillofacial Pathology Neville📚", "file_id": "BQACAgQAAxkBAAIGk2pgvy-eahZwYQ2VFdINouxbT8NvAAK5AQACwjJAUxuuEePAosGpPQQ"},
    "fallas_2018_new": {"name": "📚 فالاس 2018", "file_id": "BQACAgQAAxkBAAIGlGpgvy8Pgdch_ocJ5xm1M2X0Sq11AAJ8GQACQZ4wUcKQPM4Uta7JPQQ"},
    "borcket_2015": {"name": "📚 برکت 2015", "file_id": "BQACAgQAAxkBAAIGmGpgvy-LIzzKnBV0lclwKNR3FwbYAAJ6GQACQZ4wUdJPNIk7OD_IPQQ"},
    "borcket_2021_new": {"name": "📚 برکت 2021", "file_id": "BQACAgQAAxkBAAIGmWpgvy_Os5Uc2R3QQiyvPfXfnSy1AAJ7GQACQZ4wUUeozrm4kBgRPQQ"},
    "summitt_2013": {"name": "📚 سامیت 2013 ویرایش 4", "file_id": "BQACAgQAAxkBAAIGmmpgvy-KlCkTxAfd-KtwnRHUNXZZAAIzDwACcedBUW7ETyKrX-rFPQQ"},
    "vatandoost_minimally": {"name": "📚 دکتر وطن پور علم هنر خلاقیت", "file_id": "BQACAgQAAxkBAAIGm2pgvy8I09Zt7Gu8zUVFw9rLYGjMAAJHDwACvJcpUAczW5M3dO-TPQQ"},
    "vatandoost_supragingival": {"name": "📚 کم تهاجمی فوق لثه ای", "file_id": "BQACAgQAAxkBAAIGnGpgvy9Ebnkl_Uel1_9smYIRJ70EAAKdDgACrlSYUS7aQqHr3B2-PQQ"},
    "composite_veneers": {"name": "📚 کتاب ونیرهای کامپوزیتی", "file_id": "BQACAgQAAxkBAAIGnWpgvy9Nndfg97rwCcyDCjQML-XGAAKSDAAC_clIU7ELAAF-TJePbj0E"},
    "salam_robordam": {"name": "📚 سلام رابردم نسخه نهایی", "file_id": "BQACAgQAAxkBAAIGnmpgvy_dLdYhy_Zw7hiQc27gjTRiAAJUEgACNLowUVJS3af7qfZpPQQ"},
    "zarb": {"name": "📚 زارب", "file_id": "BQACAgQAAxkBAAIGn2pgvy-kTRIs8s7JEB5Bnz3TTC0_AAJiDwACcedBURTXihchmYGqPQQ"},
    "cohen_pathways_new": {"name": "📚 مسیر پالپ کوهن 2021", "file_id": "BQACAgQAAxkBAAIGoGpgvy9h3vqA9AhWQeu4DlBbKKIDAAJ5GQACQZ4wUXqKGX_LTxhNPQQ"},
    "ingle_2019_new2": {"name": "📚 اینگل 2019", "file_id": "BQACAgQAAxkBAAIGoWpgvy9oDgd4y_xojObGPowGXC_kAAJ4GQACQZ4wUVZqtZPB7RETPQQ"},
    "torabinejad_2020_new2": {"name": "📚 اندو ترابی نژاد 2020", "file_id": "BQACAgQAAxkBAAIGompgvy992DoYcd3Yqp00ISk2uegJAAJ3GQACQZ4wUT4BGNdjIxrVPQQ"},
    "profit_2019_new2": {"name": "📚 ارتودنسی نوین پروفیت 2019", "file_id": "BQACAgQAAxkBAAIGo2pgvy9unWLmn3qxlVFsQf4Nk1T0AALUBAACAjIxUongxTAQPk9NPQQ"},
    "contemporary_omfs": {"name": "📚 Contemporary Oral and Maxillofacial Surgery", "file_id": "BQACAgQAAxkBAAIGpGpgvy_tM5MRij9h635TRn_SjMOIAAKCDwACcedBUWz8Bm9IJqmcPQQ"},
    "malamed_local_anesthesia": {"name": "📚 بی حسی موضعی مالامد 2019", "file_id": "BQACAgQAAxkBAAIGpWpgvy-3Zyhr4DhAiJUY5swT7qbUAAKIDwACcedBUa0afnPqNLSfPQQ"},
    "omfs_vol1": {"name": "📚 Oral and Maxillofacial Surgery Volume 1", "file_id": "BQACAgQAAxkBAAIGpmpgvy_g3LdJDR2Gzlvn1GMbT5uqAAKLDwACcedBUfuepWGQJjxyPQQ"},
    "omfs_vol2": {"name": "📚 Oral and Maxillofacial Surgery Volume 2", "file_id": "BQACAgQAAxkBAAIGp2pgvy-qepBUBUpSQi6kDjTOB_ppAAKODwACcedBUf1e4TM0dlOYPQQ"},
    "omfs_vol3": {"name": "📚 Oral and Maxillofacial Surgery Volume 3", "file_id": "BQACAgQAAxkBAAIGqGpgvy8xN8LQA8RGXak4tGGL1xt-AAKPDwACcedBUTTrcCWwHB71PQQ"},
    "powers_materials": {"name": "📚 مواد دندانی اصول و کاربردها پاورز 2017", "file_id": "BQACAgQAAxkBAAIGqWpgvy--S8Kz1RxYp1fqT8hPyTgPAAKQDwACcedBUdZiTV92dFIYPQQ"},
    "van_nort": {"name": "📚 ون نورت 2013", "file_id": "BQACAgQAAxkBAAIGqmpgvy9BCZFxPdM26Er_apyZMGNuAAKRDwACcedBUSgNPIZdXBDVPQQ"},
    "stewart_removable": {"name": "📚 Stewarts Clinical Removable Partial Prosthodontics", "file_id": "BQACAgQAAxkBAAIGq2pgvy9JpS0KV_Nq1rjM-w5aSJp_AAJTEgACuMjwUBJRRDn_yM3KPQQ"},
    "infection_control": {"name": "📚 Infection Control", "file_id": "BQACAgQAAxkBAAIGrGpgvy_R4-qjNn6gJI87ks8kTN25AAK3BwACTZApUEa1rIOvrgcGPQQ"},
    "national_oral_health": {"name": "📚 کتاب ملی سلامت دهان و دندانپزشکی", "file_id": "BQACAgQAAxkBAAIGr2pgvy_weKEHPob0KxhyGNQqFox-AAKtDwACRcy4U6cnSUI4u_aqPQQ"},
    "contemporary_fixed_new": {"name": "📚 Contemporary Fixed Prosthodontics 5ed", "file_id": "BQACAgQAAxkBAAIGsGpgvy9n7BCVyHJOqKuViEUsB0AlAAIHAANiUIQKgxHz_htfYRs9BA"},
    "fundamentals_fixed": {"name": "📚 Fundamentals of Fixed Prosthodontics", "file_id": "BQACAgQAAxkBAAIGsWpgvy-oNnUb-agUoJrJQp7TWPcjAALcBgACd958A4dmg8a1k4SUPQQ"},
    "mcdonald_pediatric": {"name": "📚 McDonald and Avery's Dentistry for the Child", "file_id": "BQACAgEAAxkBAAIGsmpgvy9bp6cogyLVRsyd2SzxuJpzAAJtAQACO0NwRF64Zal2_aZpPQQ"},
    "nowak_pediatric": {"name": "📚 Arthur J. Nowak Pediatric Dentistry", "file_id": "BQACAgEAAxkBAAIGs2pgvy9rGEldjNNMgU0SnzgdlzXqAALaAANXQMlGOEINbw1wb109BA"},
    "orthodontics_principles": {"name": "📚 Orthodontics Current Principles and Techniques", "file_id": "BQACAgUAAxkBAAIGtGpgvy_yrBvPNU2woIxhkd-Gp28MAAIoAANvrclXwe2ISjMbrV89BA"},
    "beshara_ortho": {"name": "📚 ارتودنسی بیشارا", "file_id": "BQACAgQAAxkBAAIGtWpgvy8RUOb3DD9y_EUYflOxx8oxAALFDQACd958AwO4WamyxbvrPQQ"},
    "handbook_otolaryngology": {"name": "📚 Handbook of Otolaryngology Head and Neck Surgery", "file_id": "BQACAgQAAxkBAAIGt2pgvy-4BpO8aYeD0ua-s45w1T4NAAJdDQACqEOoUTowetbyj8uJPQQ"},
    "national_restorative": {"name": "📚 کتاب ملی دندانپزشکی ترمیمی", "file_id": "BQACAgQAAxkBAAIGuGpgvy_jHalxdj87v78IG30AAZQFmgAClxoAAnaYaVAIkOsfiTbXVz0E"},
    "profit_cdr_new": {"name": "📚 پروفیت CDR 2019", "file_id": "BQACAgQAAxkBAAIGuWpgvy9Mz372E7h8PAh1U1DgfzICAAK9DgACRi8QUAKuzWnaRpkcPQQ"},
    "profit_ddq": {"name": "📚 پروفیت DDQ 2019", "file_id": "BQACAgQAAxkBAAIGumpgvy-bgHBuraJVsbkvELmIAstkAALNDgACRi8QUG6RX2tfMzaePQQ"},
    "zarb_cdr": {"name": "📚 CDR زارب 2013", "file_id": "BQACAgQAAxkBAAIGu2pgvy9caXz8p90yhruRDA8eEnkTAALPDgACRi8QUDLWyGwJ4fPcPQQ"},
    "zarb_ddq": {"name": "📚 زارب DDQ 2013", "file_id": "BQACAgQAAxkBAAIGvGpgvy8WwRi7dQxqzRFrvbY1p9ENAALtDgACRi8QUKmvko2lHnQUPQQ"},
    "borcket_diagnosis": {"name": "📚 تشخیص بیماری دهان برکت CDR 2015", "file_id": "BQACAgQAAxkBAAIGvWpgvy9EvtH_0OW-8CR7nHQgp9weAAIIDwACRi8QUN5hnZkc0ZGaPQQ"},
    "carranza_ddq_2019_new": {"name": "📚 کارانزا DDQ 2019", "file_id": "BQACAgQAAxkBAAIGvmpgvy_fMhKwkVvqd7gd08yP0HOLAAKQDwACRi8QUJasreNdmk2XPQQ"},
    "elm_honar_cdr_new": {"name": "📚 علم و هنر CDR 2019", "file_id": "BQACAgQAAxkBAAIGv2pgvy96FS-1UCG-Z6odwYDZWmo7AAKSDwACRi8QUKSuzTtbTSrxPQQ"},
    "elm_honar_ddq": {"name": "📚 علم و هنر DDQ 2019", "file_id": "BQACAgQAAxkBAAIGwGpgvy_bUgABIwEFFGRC9rrSKguLxgACpQ8AAkYvEFD80CwHXkxOHj0E"},
    "peterson_cdr_new": {"name": "📚 پیترسون CDR 2019", "file_id": "BQACAgQAAxkBAAIGwWpgvy9R_6ZSu_FmlQq5g6udIzcLAAJ0EAACRi8QULwYEQFQCtcMPQQ"},
    "torabinejad_dsq": {"name": "📚 ترابی نژاد DSQ", "file_id": "BQACAgQAAxkBAAIGw2pgvy-cHiUtu0ykE4njYOFskmn4AAI0EQACj9kRUFf2OsqTT6tfPQQ"},
    "fallas_2018_cdr": {"name": "📚 CDR فالاس ۲۰۱۸", "file_id": "BQACAgQAAxkBAAIGxWpgvy_CuEoniSeEMsBVpNMIc1nJAAIpFgACFbihUesdaQO2KOqVPQQ"},
    "rosenthal_green": {"name": "📚 اکسیر سبز رزنتال ۲۰۱۶", "file_id": "BQACAgQAAxkBAAIGxmpgvy-795JaQFT_2BpktKfjZ4iOAAL2EwACwgopUwj6SNQgcq2_PQQ"},
    "mccracken_removable_new": {"name": "📚 McCracken's Removable Partial Prosthodontics", "file_id": "BQACAgQAAxkBAAIGx2pgvy9TbPzobqWX_XxOLI_TIS9WAAL-IgACPpeYUULJ9p6Ra1IjPQQ"},
    "ceramic_veneers_new": {"name": "📚 Ceramic Veneers", "file_id": "BQACAgIAAxkBAAIGyGpgvy_nK7MN-0PSsl2x9KjJqpvQAAIeAwAC1GpISxhbEgPC_-0cPQQ"},
    "peterson_oral_surgery": {"name": "📚 جراحی دهان فک و صورت پیترسون هاپ ۲۰۱۹", "file_id": "BQACAgQAAxkBAAIGR2pgvSnSoynt3le_zx6tJlfa-uQaAAKGGAACs0bpUaTnInugyfpsPQQ"},
    "bone_soft_tissue": {"name": "📚 Bone and Soft Tissue Augmentation in Implantology", "file_id": "BQACAgIAAxkBAAIGSGpgvSm1-FYxh_m75SuoovusQkhvAAIHQAAC1tOpSZQ43w63UgwhPQQ"},
    "guyton_summary": {"name": "📚 خلاصه فیزیولوژی گایتون 2016", "file_id": "BQACAgQAAxkBAAIGS2pgvSlI2vlNZIDPaIo53vXPIAcxAAJIIAACa6VJUsp055Kfj8XAPQQ"},
    "rosenstiel_fixed": {"name": "📚 پروتز های ثابت دندانی روزنتایل", "file_id": "BQACAgQAAxkBAAIGSmpgvSnrisumyD02LuOlwwrBIqYjAAJ9HwAC2__pUbZozt-l2vrqPQQ"},
    "white_pharoah_9th": {"name": "📚 White and Pharoah's Oral Radiology 9th Edition", "file_id": "BQACAgQAAxkBAAIGTGpgvSnh-yzCrcLkX25Stdks6A7fAAJZGwACL3p4UM6jOinP7xb6PQQ"},
    "stewart_partial_summary": {"name": "📚 خلاصه کتاب پروتز های پارسیل متحرک استوارت", "file_id": "BQACAgQAAxkBAAIGTWpgvSkClDWdva98FG9Hq2zo7tZuAAJkHgACN4tJUAIinV5aw4J3PQQ"},
    "murray": {"name": "📚 مورای فارسی", "file_id": "BQACAgEAAxkBAAIGTmpgvSnIGNKOXxhnN_Mti_dpqGFHAAJqAQACIHyBREpAWgJiu3qUPQQ"},
    "asadi_culture": {"name": "📚 فرهنگ و تمدن اسعدی", "file_id": "BQACAgQAAxkBAAIGT2pgvSnIY0rSwkIBvre-TIr2bkD6AALfIgACyPM4UMWJp51ZlEeOPQQ"},
    "sturdevant_operative_full": {"name": "📚 Sturdevant’s Art and Science of Operative Dentistry", "file_id": "BQACAgIAAxkBAAIGUGpgvSnaBGLE-AdWviWihjkKPkQvAAJliQACWAI4SlZFahfBxXZSPQQ"},
    "all_on_x": {"name": "📚 ALL ON X", "file_id": "BQACAgIAAxkBAAIGUWpgvSkvMZykSTtgsigoj5xLfDsSAALuQgACbzfYSi5BSoemaUp7PQQ"},
}

bot = telebot.TeleBot(TOKEN)

def is_subscribed(user_id):
    try:
        status = bot.get_chat_member(CHANNEL_ID, user_id).status
        return status in ['member', 'administrator', 'creator']
    except:
        return False

# ================= /start =================
@bot.message_handler(commands=['start'])
def start(message):
    markup = InlineKeyboardMarkup(row_width=1)
    for key, res in RESOURCES.items():
        markup.add(InlineKeyboardButton(res["name"], callback_data=key))
 
    bot.reply_to(message, "👋 خوش آمدی!\n\n✅ لیست این ربات اپدیت میشه و منابع روز به روز افزایش پیدا میکنه\nبرای تهیه دوره و آموزش‌های کامل یه سر به کانالمون بزن!\n\n📚 منابع دندانپزشکی:", reply_markup=markup)

# ================= هندل کلیک =================
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    global total_downloads, user_joins
    if call.data in RESOURCES:
        if not is_subscribed(call.from_user.id):
            markup = InlineKeyboardMarkup(row_width=1)
            markup.add(InlineKeyboardButton("🔔 عضویت در کانال", url=f"https://t.me/{CHANNEL_ID.strip('@')}"))
            markup.add(InlineKeyboardButton("✅ چک کردن عضویت", callback_data=f"check_{call.data}"))
         
            bot.answer_callback_query(call.id, "❗️ باید عضو کانال باشی!", show_alert=True)
            bot.send_message(call.message.chat.id, "برای دریافت این فایل باید در کانال عضو شوید:", reply_markup=markup)
            return
     
        res = RESOURCES[call.data]
        try:
            protect = True
          
            if res["file_id"].startswith("BAACAg"):
                bot.send_video(
                    call.message.chat.id,
                    res["file_id"],
                    caption=f"🎥 {res['name']}\n\n🔗 @{CHANNEL_ID.strip('@')}",
                    protect_content=protect
                )
            else:
                bot.send_document(
                    call.message.chat.id,
                    res["file_id"],
                    caption=f"📖 {res['name']}\n\n🔗 @{CHANNEL_ID.strip('@')}",
                    protect_content=protect
                )
         
            bot.answer_callback_query(call.id, "📤 ارسال شد ✅")
         
            total_downloads += 1
            downloads_per_resource[call.data] = downloads_per_resource.get(call.data, 0) + 1
         
        except:
            bot.send_message(call.message.chat.id, "❌ خطا در ارسال فایل.")
    elif call.data.startswith("check_"):
        resource_key = call.data.split("_", 1)[1]
        if is_subscribed(call.from_user.id):
            bot.answer_callback_query(call.id, "✅ عضویت تأیید شد!")
            user_joins += 1
          
            res = RESOURCES[resource_key]
            protect = True
            if res["file_id"].startswith("BAACAg"):
                bot.send_video(call.message.chat.id, res["file_id"], caption=f"🎥 {res['name']}", protect_content=protect)
            else:
                bot.send_document(call.message.chat.id, res["file_id"], caption=f"📖 {res['name']}", protect_content=protect)
        else:
            bot.answer_callback_query(call.id, "❌ هنوز عضو نشده‌اید!", show_alert=True)

# ================= ارسال خودکار آمار =================
def auto_send_stats():
    while True:
        time.sleep(3600)
        try:
            text = f"""📊 **گزارش ساعتی ربات** 📊
🕒 زمان: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
👥 تعداد جوین موفق: {user_joins}
⬇️ تعداد کل دانلود: {total_downloads}
📚 دانلود هر منبع:
"""
            for key, count in sorted(downloads_per_resource.items(), key=lambda x: x[1], reverse=True):
                name = RESOURCES[key]["name"]
                text += f"• {name}: {count} بار\n"
            bot.send_message(ADMIN_ID, text)
        except:
            pass

# ================= دستور آمار =================
@bot.message_handler(commands=['stats'])
def stats(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "⛔️ فقط مالک ربات می‌تواند آمار را ببیند.")
        return
 
    text = f"""📊 **آمار ربات** 📊
🕒 زمان: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
👥 تعداد جوین موفق: {user_joins}
⬇️ تعداد کل دانلود: {total_downloads}
📚 دانلود هر منبع:
"""
    for key, count in sorted(downloads_per_resource.items(), key=lambda x: x[1], reverse=True):
        name = RESOURCES[key]["name"]
        text += f"• {name}: {count} بار\n"
  
    bot.reply_to(message, text)

# ================= شروع ربات =================
print("✅ ربات در حال اجراست...")
threading.Thread(target=auto_send_stats, daemon=True).start()
bot.infinity_polling()