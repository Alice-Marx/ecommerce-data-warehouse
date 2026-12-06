package com.example.dw;

import java.io.Serializable;

public class RealtimeMetric implements Serializable {
    private long windowStart;
    private long windowEnd;
    private long viewCount;
    private long cartCount;
    private long orderCount;
    private long payCount;
    private double payAmount;

    public RealtimeMetric() {
    }

    public RealtimeMetric(
            long windowStart,
            long windowEnd,
            long viewCount,
            long cartCount,
            long orderCount,
            long payCount,
            double payAmount) {
        this.windowStart = windowStart;
        this.windowEnd = windowEnd;
        this.viewCount = viewCount;
        this.cartCount = cartCount;
        this.orderCount = orderCount;
        this.payCount = payCount;
        this.payAmount = payAmount;
    }

    public long getWindowStart() {
        return windowStart;
    }

    public void setWindowStart(long windowStart) {
        this.windowStart = windowStart;
    }

    public long getWindowEnd() {
        return windowEnd;
    }

    public void setWindowEnd(long windowEnd) {
        this.windowEnd = windowEnd;
    }

    public long getViewCount() {
        return viewCount;
    }

    public void setViewCount(long viewCount) {
        this.viewCount = viewCount;
    }

    public long getCartCount() {
        return cartCount;
    }

    public void setCartCount(long cartCount) {
        this.cartCount = cartCount;
    }

    public long getOrderCount() {
        return orderCount;
    }

    public void setOrderCount(long orderCount) {
        this.orderCount = orderCount;
    }

    public long getPayCount() {
        return payCount;
    }

    public void setPayCount(long payCount) {
        this.payCount = payCount;
    }

    public double getPayAmount() {
        return payAmount;
    }

    public void setPayAmount(double payAmount) {
        this.payAmount = payAmount;
    }

    @Override
    public String toString() {
        return "RealtimeMetric{"
                + "windowStart=" + windowStart
                + ", windowEnd=" + windowEnd
                + ", viewCount=" + viewCount
                + ", cartCount=" + cartCount
                + ", orderCount=" + orderCount
                + ", payCount=" + payCount
                + ", payAmount=" + payAmount
                + '}';
    }
}
