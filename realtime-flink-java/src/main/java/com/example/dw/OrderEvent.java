package com.example.dw;

import java.io.Serializable;

public class OrderEvent implements Serializable {
    private String eventId;
    private long eventTime;
    private String userId;
    private String productId;
    private String eventType;
    private double amount;
    private String sessionId;

    public OrderEvent() {
    }

    public String getEventId() {
        return eventId;
    }

    public void setEventId(String eventId) {
        this.eventId = eventId;
    }

    public long getEventTime() {
        return eventTime;
    }

    public void setEventTime(long eventTime) {
        this.eventTime = eventTime;
    }

    public String getUserId() {
        return userId;
    }

    public void setUserId(String userId) {
        this.userId = userId;
    }

    public String getProductId() {
        return productId;
    }

    public void setProductId(String productId) {
        this.productId = productId;
    }

    public String getEventType() {
        return eventType;
    }

    public void setEventType(String eventType) {
        this.eventType = eventType;
    }

    public double getAmount() {
        return amount;
    }

    public void setAmount(double amount) {
        this.amount = amount;
    }

    public String getSessionId() {
        return sessionId;
    }

    public void setSessionId(String sessionId) {
        this.sessionId = sessionId;
    }

    @Override
    public String toString() {
        return "OrderEvent{"
                + "eventId='" + eventId + '\''
                + ", eventTime=" + eventTime
                + ", userId='" + userId + '\''
                + ", productId='" + productId + '\''
                + ", eventType='" + eventType + '\''
                + ", amount=" + amount
                + ", sessionId='" + sessionId + '\''
                + '}';
    }
}
