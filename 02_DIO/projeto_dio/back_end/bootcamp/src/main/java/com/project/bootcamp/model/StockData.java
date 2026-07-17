package com.project.bootcamp.model;

import java.time.LocalDate;

public interface StockData {

    Long getId();

    void setId(Long id);

    String getName();

    void setName(String name);

    Double getPrice();

    void setPrice(Double price);

    LocalDate getDate();

    void setDate(LocalDate date);

    Double getVariation();

    void setVariation(Double variation);
}
