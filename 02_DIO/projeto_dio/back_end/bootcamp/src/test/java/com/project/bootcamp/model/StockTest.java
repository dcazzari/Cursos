package com.project.bootcamp.model;

import org.junit.jupiter.api.Test;

import java.time.LocalDate;

import static org.junit.jupiter.api.Assertions.assertEquals;

class StockTest {

    @Test
    void gettersShouldReturnValuesSetBySetters() {
        LocalDate date = LocalDate.of(2022, 3, 15);
        Stock stock = new Stock();

        stock.setId(3L);
        stock.setName("BBAS3");
        stock.setPrice(33.33);
        stock.setDate(date);
        stock.setVariation(0.75);

        assertEquals(3L, stock.getId());
        assertEquals("BBAS3", stock.getName());
        assertEquals(33.33, stock.getPrice());
        assertEquals(date, stock.getDate());
        assertEquals(0.75, stock.getVariation());
    }
}
