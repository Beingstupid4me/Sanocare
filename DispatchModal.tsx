"use client";
import { useState } from "react";
import { BookingRow, Paramedic, SERVICE_LABELS } from "@/lib/supabase";

export function useDispatchLogic(booking: BookingRow | null, paramedics: Paramedic[]) {
  const [selectedParamedic, setSelectedParamedic] = useState<string>("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleDispatch = async (onDispatch: Function, onClose: Function) => {
    if (!selectedParamedic || !booking) {
      setError("Please select a paramedic");
      return;
    }

    setIsSubmitting(true);
    setError(null);

    const paramedic = paramedics.find((p) => p.id === selectedParamedic);
    if (!paramedic) {
      setError("Invalid paramedic selected");
      setIsSubmitting(false);
      return;
    }

    const result = await onDispatch(booking.id, selectedParamedic);

    if (result.success) {
      const gps = booking.gps_location as { lat: number; lng: number } | null;
      const mapsLink = gps?.lat && gps?.lng
        ? `https://www.google.com/maps?q=${gps.lat},${gps.lng}`
        : `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(booking.manual_address)}`;

      const message = `🚨 *New Assignment*
👤 *Patient:* ${booking.patient_name}
📞 *Phone:* ${booking.phone}
🩺 *Service:* ${SERVICE_LABELS[booking.service_category] || booking.service_category}
📍 *Address:* ${booking.manual_address}
🗺️ *Maps:* ${mapsLink}
Please proceed immediately.`;

      const whatsappPhone = paramedic.phone.replace(/\s+/g, "").replace(/^\+/, "");
      const whatsappUrl = `https://wa.me/${whatsappPhone}?text=${encodeURIComponent(message)}`;

      window.open(whatsappUrl, "_blank");
      setSelectedParamedic("");
      onClose();
    } else {
      setError(result.error || "Failed to dispatch");
    }
    setIsSubmitting(false);
  };

  return { selectedParamedic, setSelectedParamedic, isSubmitting, error, handleDispatch };
}